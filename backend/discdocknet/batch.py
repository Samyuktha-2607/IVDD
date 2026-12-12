"""Reproducible batch docking for the DiscDockNet five-by-five study panel."""

from __future__ import annotations

import argparse
import itertools
import json
import math
import os
import re
import tempfile
from collections.abc import Mapping
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .docking import (
    get_vina_version,
    run_vina_docking,
)
from .scoring import ligand_efficiency


EXPECTED_COMPOUNDS = (
    "Curcumin",
    "Quercetin",
    "Resveratrol",
    "Melatonin",
    "Baicalein",
)
EXPECTED_TARGETS = ("IKBKB", "IL1B", "MMP13", "NLRP3", "SIRT1")
DEFAULT_MANIFEST_PATH = (
    Path(__file__).resolve().parents[1] / "data" / "study_manifest.json"
)


class BatchManifestError(ValueError):
    """Raised when the study manifest is incomplete or malformed."""


def _read_manifest(path: Path) -> dict[str, Any]:
    try:
        with path.open(encoding="utf-8") as manifest_file:
            manifest = json.load(manifest_file)
    except (OSError, json.JSONDecodeError) as exc:
        raise BatchManifestError(f"Could not read study manifest {path}: {exc}") from exc

    if not isinstance(manifest, dict) or manifest.get("manifest_version") != 1:
        raise BatchManifestError("Manifest must be an object with manifest_version 1")

    compounds = manifest.get("compounds")
    targets = manifest.get("targets")
    if not isinstance(compounds, list) or not isinstance(targets, list):
        raise BatchManifestError("Manifest must contain compounds and targets lists")

    _validate_panel(compounds, EXPECTED_COMPOUNDS, "compound")
    _validate_panel(targets, EXPECTED_TARGETS, "target")
    for compound in compounds:
        _validate_provenance(compound, "compound")
        count = compound.get("heavy_atom_count")
        if count is not None and (
            not isinstance(count, int) or isinstance(count, bool) or count <= 0
        ):
            raise BatchManifestError(
                f"Compound {compound['id']} heavy_atom_count must be a positive "
                "integer or null"
            )
    for target in targets:
        _validate_provenance(target, "target")
        site = target.get("site")
        if not isinstance(site, dict):
            raise BatchManifestError(f"Target {target['id']} must define a site object")

    return manifest


def _validate_panel(
    entries: list[Any],
    expected_ids: tuple[str, ...],
    panel_name: str,
) -> None:
    ids = [
        entry.get("id")
        for entry in entries
        if isinstance(entry, dict) and isinstance(entry.get("id"), str)
    ]
    if len(ids) != len(entries) or len(set(ids)) != len(ids):
        raise BatchManifestError(
            f"Manifest {panel_name}s must each have one unique string id"
        )
    if set(ids) != set(expected_ids):
        raise BatchManifestError(
            f"Manifest must contain exactly these {panel_name}s: "
            + ", ".join(expected_ids)
        )


def _validate_provenance(entry: Mapping[str, Any], label: str) -> None:
    for field in ("confidence", "provenance"):
        if not isinstance(entry.get(field), str) or not entry[field].strip():
            raise BatchManifestError(
                f"{label} must provide a non-empty {field} string"
            )


def _resolve_input(manifest_directory: Path, value: Any) -> Path | None:
    if not isinstance(value, str) or not value.strip():
        return None
    path = Path(value)
    if not path.is_absolute():
        path = manifest_directory / path
    return path.resolve()


def _site_error(site: Mapping[str, Any]) -> str | None:
    if not isinstance(site.get("confidence"), str) or not site["confidence"].strip():
        return "binding-site confidence is missing"
    if not isinstance(site.get("provenance"), str) or not site["provenance"].strip():
        return "binding-site provenance is missing"
    if not isinstance(site.get("evidence"), str) or not site["evidence"].strip():
        return "binding-site evidence is missing"
    references = site.get("references")
    if (
        not isinstance(references, list)
        or not references
        or any(
            not isinstance(reference, str) or not reference.strip()
            for reference in references
        )
    ):
        return "binding-site references must contain at least one non-empty reference"
    if not isinstance(site.get("validation_status"), str):
        return "binding-site validation_status is missing"
    if site.get("validation_status") != "validated":
        return "binding site is not marked validated"

    for field in ("center", "box_size"):
        values = site.get(field)
        if not isinstance(values, list) or len(values) != 3:
            return f"binding-site {field} must contain three values"
        if any(
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
            for value in values
        ):
            return f"binding-site {field} must contain finite numeric values"
        if field == "box_size" and any(value <= 0 for value in values):
            return "binding-site box_size dimensions must be greater than zero"
    return None


def _pdbqt_error(path: Path, label: str) -> str | None:
    try:
        if path.stat().st_size == 0:
            return f"{label} PDBQT file is empty"
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError as exc:
        return f"could not read {label} PDBQT file: {exc}"

    atom_lines = [
        (line_number, line)
        for line_number, line in enumerate(lines, start=1)
        if line[:6].strip() in {"ATOM", "HETATM"}
    ]
    if not atom_lines:
        return f"{label} PDBQT contains no ATOM/HETATM records"

    for line_number, line in atom_lines:
        if len(line) < 78:
            return (
                f"{label} PDBQT atom record on line {line_number} "
                "is too short for PDBQT fields"
            )
        try:
            int(line[6:11].strip())
            atom_name = line[12:16].strip()
            coordinates = [
                float(line[30:38]),
                float(line[38:46]),
                float(line[46:54]),
            ]
            charge_and_type = line[70:].split()
            if len(charge_and_type) < 2:
                raise ValueError("partial charge or AutoDock atom type is missing")
            partial_charge = float(charge_and_type[-2])
            atom_type = charge_and_type[-1]
        except ValueError as exc:
            return (
                f"{label} PDBQT atom record on line {line_number} "
                f"has invalid fields: {exc}"
            )
        if not atom_name:
            return (
                f"{label} PDBQT atom record on line {line_number} "
                "has no atom name"
            )
        if not all(math.isfinite(value) for value in coordinates):
            return (
                f"{label} PDBQT atom record on line {line_number} "
                "has non-finite coordinates"
            )
        if not math.isfinite(partial_charge):
            return (
                f"{label} PDBQT atom record on line {line_number} "
                "has a non-finite partial charge"
            )
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9]*", atom_type):
            return (
                f"{label} PDBQT atom record on line {line_number} "
                "has an invalid AutoDock atom type"
            )
    return None


def _json_safe(value: Any) -> Any:
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if isinstance(value, Mapping):
        return {key: _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    return value


def _write_json(path: Path, content: Mapping[str, Any]) -> None:
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            json.dump(content, temporary_file, indent=2, allow_nan=False)
            temporary_file.write("\n")
            temporary_file.flush()
            os.fsync(temporary_file.fileno())
        os.replace(temporary_path, path)
    except Exception:
        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()
        raise


def _timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def _pair_filename(compound_id: str, target_id: str, suffix: str) -> str:
    return f"{compound_id}__{target_id}{suffix}"


def run_batch(
    manifest_path: str | Path = DEFAULT_MANIFEST_PATH,
    output_dir: str | Path | None = None,
    *,
    exhaustiveness: int = 8,
    seed: int = 0,
) -> dict[str, Any]:
    """Run eligible manifest pairs and save per-pair JSON and pose files.

    Relative structure paths are resolved from the manifest's directory.
    The output directory must not already exist so previous run artifacts are
    never overwritten.
    """
    if exhaustiveness < 1:
        raise ValueError("exhaustiveness must be at least 1")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an integer")

    manifest_file = Path(manifest_path).resolve()
    manifest = _read_manifest(manifest_file)
    manifest_directory = manifest_file.parent
    compounds = {item["id"]: item for item in manifest["compounds"]}
    targets = {item["id"]: item for item in manifest["targets"]}
    output_path = Path(output_dir) if output_dir is not None else None
    if output_path is None:
        output_path = (
            manifest_directory
            / "results"
            / "batch"
            / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
        )
    output_path = output_path.resolve()
    output_path.mkdir(parents=True, exist_ok=False)

    records: list[dict[str, Any]] = []
    ready_records: list[dict[str, Any]] = []
    for compound_id, target_id in itertools.product(
        EXPECTED_COMPOUNDS,
        EXPECTED_TARGETS,
    ):
        compound = compounds[compound_id]
        target = targets[target_id]
        ligand_path = _resolve_input(manifest_directory, compound.get("ligand_path"))
        receptor_path = _resolve_input(manifest_directory, target.get("receptor_path"))
        missing_inputs = []
        if ligand_path is None:
            missing_inputs.append("ligand path is not provided")
        elif not ligand_path.is_file():
            missing_inputs.append(f"ligand file not found: {ligand_path}")
        if receptor_path is None:
            missing_inputs.append("receptor path is not provided")
        elif not receptor_path.is_file():
            missing_inputs.append(f"receptor file not found: {receptor_path}")

        invalid_inputs = []
        if ligand_path is not None and ligand_path.is_file():
            ligand_error = _pdbqt_error(ligand_path, "ligand")
            if ligand_error:
                invalid_inputs.append(ligand_error)
        if receptor_path is not None and receptor_path.is_file():
            receptor_error = _pdbqt_error(receptor_path, "receptor")
            if receptor_error:
                invalid_inputs.append(receptor_error)

        site = target["site"]
        record: dict[str, Any] = {
            "compound": {
                "id": compound_id,
                "ligand_path": str(ligand_path) if ligand_path else None,
                "heavy_atom_count": compound.get("heavy_atom_count"),
                "confidence": compound["confidence"],
                "provenance": compound["provenance"],
            },
            "target": {
                "id": target_id,
                "receptor_path": str(receptor_path) if receptor_path else None,
                "site": _json_safe(site),
                "confidence": target["confidence"],
                "provenance": target["provenance"],
            },
            "parameters": {
                "exhaustiveness": exhaustiveness,
                "seed": seed,
                "cpu": 1,
            },
            "software": {
                "name": "AutoDock Vina",
                "version": None,
            },
            "site_checks_note": (
                "Automated metadata checks do not establish scientific validity."
            ),
            "status": "pending",
            "reason": None,
            "started_at": None,
            "finished_at": None,
            "poses": [],
            "pose_file": None,
            "scores": None,
        }

        if missing_inputs or invalid_inputs:
            record["status"] = (
                "skipped_invalid_inputs"
                if invalid_inputs
                else "skipped_missing_inputs"
            )
            record["reason"] = "; ".join(missing_inputs + invalid_inputs)
        else:
            invalid_site = _site_error(site)
            if invalid_site:
                record["status"] = "skipped_unvalidated_site"
                record["reason"] = invalid_site
            else:
                ready_records.append(record)
        records.append(record)

    version_error = None
    version = None
    if ready_records:
        try:
            version = get_vina_version()
        except Exception as exc:
            version_error = f"{type(exc).__name__}: {exc}"

    for record in ready_records:
        record["software"]["version"] = version
        record["started_at"] = _timestamp()
        if version_error:
            record["status"] = "failed"
            record["reason"] = f"Could not determine Vina version: {version_error}"
            record["finished_at"] = _timestamp()
            continue

        compound = record["compound"]
        target = record["target"]
        pose_filename = _pair_filename(
            compound["id"],
            target["id"],
            "_poses.pdbqt",
        )
        pose_path = output_path / pose_filename
        try:
            poses = run_vina_docking(
                receptor_pdbqt=target["receptor_path"],
                ligand_pdbqt=compound["ligand_path"],
                center=tuple(float(value) for value in target["site"]["center"]),
                box_size=tuple(float(value) for value in target["site"]["box_size"]),
                exhaustiveness=exhaustiveness,
                seed=seed,
                pose_output_path=pose_path,
            )
            if not poses:
                raise RuntimeError("Vina returned no poses")
            best_affinity = float(poses[0]["affinity_kcal_mol"])
            heavy_atoms = compound["heavy_atom_count"]
            record["status"] = "completed"
            record["poses"] = poses
            record["pose_file"] = pose_filename
            record["scores"] = {
                "best_affinity_kcal_mol": best_affinity,
                "ligand_efficiency": (
                    ligand_efficiency(best_affinity, heavy_atoms)
                    if heavy_atoms is not None
                    else None
                ),
            }
            record["reason"] = None
        except Exception as exc:
            record["status"] = "failed"
            record["reason"] = f"{type(exc).__name__}: {exc}"
            try:
                if pose_path.exists():
                    pose_path.unlink()
            except OSError as cleanup_error:
                record["pose_cleanup_error"] = str(cleanup_error)
        record["finished_at"] = _timestamp()

    summary_results = []
    result_write_errors = []
    for record in records:
        result_filename = _pair_filename(
            record["compound"]["id"],
            record["target"]["id"],
            ".json",
        )
        try:
            _write_json(output_path / result_filename, record)
        except Exception as exc:
            record["status"] = "failed"
            record["reason"] = (
                f"Could not save per-pair result: {type(exc).__name__}: {exc}"
            )
            result_write_errors.append(
                {
                    "compound": record["compound"]["id"],
                    "target": record["target"]["id"],
                    "error": record["reason"],
                }
            )
        summary_results.append(
            {
                "compound": record["compound"]["id"],
                "target": record["target"]["id"],
                "status": record["status"],
                "reason": record["reason"],
                "result_file": result_filename,
            }
        )

    counts = _status_counts(records)
    summary = _build_summary(
        manifest,
        manifest_file,
        exhaustiveness,
        seed,
        records,
        counts,
        summary_results,
        result_write_errors,
    )
    try:
        _write_json(output_path / "batch_summary.json", summary)
    except Exception as exc:
        raise OSError(
            f"Could not save final batch summary in {output_path}: {exc}"
        ) from exc
    return summary


def _status_counts(records: list[dict[str, Any]]) -> dict[str, int]:
    statuses = (
        "completed",
        "skipped_missing_inputs",
        "skipped_invalid_inputs",
        "skipped_unvalidated_site",
        "failed",
    )
    return {
        status: sum(record["status"] == status for record in records)
        for status in statuses
    }


def _build_summary(
    manifest: Mapping[str, Any],
    manifest_file: Path,
    exhaustiveness: int,
    seed: int,
    records: list[dict[str, Any]],
    counts: Mapping[str, int],
    summary_results: list[dict[str, Any]],
    result_write_errors: list[dict[str, str]],
) -> dict[str, Any]:
    return {
        "study_id": manifest.get("study_id"),
        "manifest_path": str(manifest_file),
        "created_at": _timestamp(),
        "parameters": {
            "exhaustiveness": exhaustiveness,
            "seed": seed,
            "cpu": 1,
        },
        "total_combinations": len(records),
        "counts": dict(counts),
        "result_write_errors": result_write_errors,
        "results": summary_results,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--manifest",
        type=Path,
        default=DEFAULT_MANIFEST_PATH,
        help="Study JSON manifest (default: backend/data/study_manifest.json)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        help="New, non-existent directory for this batch's outputs",
    )
    parser.add_argument("--exhaustiveness", type=int, default=8)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args(argv)

    try:
        summary = run_batch(
            manifest_path=args.manifest,
            output_dir=args.output_dir,
            exhaustiveness=args.exhaustiveness,
            seed=args.seed,
        )
    except (BatchManifestError, OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(summary, indent=2))
    return 0 if summary["counts"]["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
