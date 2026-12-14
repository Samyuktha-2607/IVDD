"""Reproducibly retrieve and prepare PubChem ligands for AutoDock Vina."""

from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.metadata
import json
import math
import os
import re
import shutil
import tempfile
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Callable, Sequence

import requests
from rdkit import Chem, rdBase
from rdkit.Chem import AllChem, Descriptors, rdMolDescriptors
from meeko import MoleculePreparation, PDBQTWriterLegacy


PUBCHEM_BASE_URL = "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound"
DEFAULT_DATA_DIR = Path(__file__).resolve().parents[1] / "data"
CONFORMER_SEED = 2026
REQUEST_TIMEOUT_SECONDS = 30


@dataclass(frozen=True)
class CompoundSpec:
    name: str
    pubchem_cid: int
    expected_inchikey: str


STUDY_COMPOUNDS = (
    CompoundSpec("Curcumin", 969516, "VFLDPWHFBUODDF-FCXRPNKRSA-N"),
    CompoundSpec("Quercetin", 5280343, "REFJWTPEDVJJIY-UHFFFAOYSA-N"),
    CompoundSpec("Resveratrol", 445154, "LUKBXSAWLPMMSZ-OWOJBTEDSA-N"),
    CompoundSpec("Melatonin", 896, "DRLFMBDRBRZALE-UHFFFAOYSA-N"),
    CompoundSpec("Baicalein", 5281605, "FXNFHKRTJBSTCS-UHFFFAOYSA-N"),
)

SUPPORTED_VINA_ATOM_TYPES = frozenset(
    {
        "A",
        "C",
        "N",
        "NA",
        "O",
        "OA",
        "S",
        "SA",
        "P",
        "F",
        "Cl",
        "Br",
        "I",
        "HD",
        "H",
        "Mg",
        "Mn",
        "Zn",
        "Ca",
        "Fe",
        "Cu",
        "Co",
        "Ni",
    }
)
HYDROGEN_VINA_ATOM_TYPES = frozenset({"H", "HD"})


class LigandPreparationError(RuntimeError):
    """Raised when a source structure cannot be prepared safely."""


def _get_response(
    url: str,
    http_get: Callable[..., Any],
) -> Any:
    response = http_get(url, timeout=REQUEST_TIMEOUT_SECONDS)
    response.raise_for_status()
    return response


def _parse_pubchem_sdf(sdf_bytes: bytes) -> Chem.Mol:
    if not sdf_bytes.strip():
        raise LigandPreparationError("PubChem returned an empty SDF record")
    try:
        sdf_text = sdf_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise LigandPreparationError("PubChem SDF was not valid UTF-8") from exc

    molecule = Chem.MolFromMolBlock(
        sdf_text,
        sanitize=True,
        removeHs=False,
        strictParsing=True,
    )
    if molecule is None or molecule.GetNumAtoms() == 0:
        raise LigandPreparationError("RDKit could not parse the PubChem SDF record")
    return molecule


def fetch_pubchem_sdf(
    cid: int,
    http_get: Callable[..., Any] | None = None,
) -> tuple[bytes, str]:
    """Fetch a PubChem 3D SDF, falling back to its 2D SDF when absent."""
    if isinstance(cid, bool) or cid <= 0:
        raise ValueError("PubChem CID must be a positive integer")
    get = http_get or requests.get

    for record_type in ("3d", "2d"):
        url = f"{PUBCHEM_BASE_URL}/cid/{cid}/SDF?record_type={record_type}"
        response = get(url, timeout=REQUEST_TIMEOUT_SECONDS)
        if response.status_code == 404 and record_type == "3d":
            continue
        response.raise_for_status()
        sdf_bytes = response.content
        _parse_pubchem_sdf(sdf_bytes)
        return sdf_bytes, record_type

    raise LigandPreparationError(f"PubChem has no SDF record for CID {cid}")


def fetch_pubchem_properties(
    cid: int,
    http_get: Callable[..., Any] | None = None,
) -> dict[str, Any]:
    """Fetch CID, formula and PubChem molecular weight for cross-checking."""
    get = http_get or requests.get
    url = (
        f"{PUBCHEM_BASE_URL}/cid/{cid}/property/"
        "MolecularFormula,MolecularWeight,InChIKey/JSON"
    )
    response = _get_response(url, get)
    try:
        property_rows = response.json()["PropertyTable"]["Properties"]
        row = next(item for item in property_rows if item.get("CID") == cid)
        formula = row["MolecularFormula"]
        molecular_weight_text = str(row["MolecularWeight"])
        molecular_weight_decimal = Decimal(molecular_weight_text)
        molecular_weight = float(molecular_weight_decimal)
        molecular_weight_tolerance = float(
            abs(Decimal(1).scaleb(molecular_weight_decimal.as_tuple().exponent))
            / 2
            + Decimal("0.000000001")
        )
        inchikey = row["InChIKey"]
    except (KeyError, StopIteration, TypeError, ValueError, InvalidOperation) as exc:
        raise LigandPreparationError(
            f"PubChem properties response for CID {cid} was incomplete"
        ) from exc
    if not math.isfinite(molecular_weight) or molecular_weight <= 0:
        raise LigandPreparationError(
            f"PubChem molecular weight for CID {cid} was invalid"
        )
    if not isinstance(inchikey, str) or not re.fullmatch(
        r"[A-Z]{14}-[A-Z]{10}-[A-Z]",
        inchikey,
    ):
        raise LigandPreparationError(f"PubChem InChIKey for CID {cid} was invalid")
    return {
        "cid": cid,
        "molecular_formula": formula,
        "molecular_weight": molecular_weight,
        "molecular_weight_tolerance": molecular_weight_tolerance,
        "inchikey": inchikey,
        "source_url": url,
    }


def _optimize_molecule(molecule: Chem.Mol) -> tuple[str, float]:
    """Minimize a prepared conformer with MMFF94s, falling back to UFF."""
    mmff_properties = AllChem.MMFFGetMoleculeProperties(
        molecule,
        mmffVariant="MMFF94s",
    )
    if mmff_properties is not None:
        force_field = AllChem.MMFFGetMoleculeForceField(molecule, mmff_properties)
        force_field_name = "MMFF94s"
    elif AllChem.UFFHasAllMoleculeParams(molecule):
        force_field = AllChem.UFFGetMoleculeForceField(molecule)
        force_field_name = "UFF"
    else:
        raise LigandPreparationError(
            "RDKit found no supported MMFF94s or UFF parameters for this molecule"
        )

    if force_field is None:
        raise LigandPreparationError(
            f"RDKit could not initialize the {force_field_name} force field"
        )
    if force_field.Minimize(maxIts=1000) != 0:
        raise LigandPreparationError(
            f"{force_field_name} geometry optimization did not converge"
        )
    energy = float(force_field.CalcEnergy())
    if not math.isfinite(energy):
        raise LigandPreparationError("Geometry optimization returned a non-finite energy")
    return force_field_name, energy


def _prepare_geometry(
    source_molecule: Chem.Mol,
    seed: int,
) -> tuple[Chem.Mol, bool, str, float]:
    """Add explicit hydrogens, embed when needed, and optimize geometry."""
    has_3d_coordinates = (
        source_molecule.GetNumConformers() > 0
        and source_molecule.GetConformer().Is3D()
    )
    molecule = Chem.Mol(source_molecule)

    if has_3d_coordinates:
        molecule = Chem.AddHs(molecule, addCoords=True)
    else:
        molecule.RemoveAllConformers()
        molecule = Chem.AddHs(molecule)
        parameters = AllChem.ETKDGv3()
        parameters.randomSeed = seed
        if AllChem.EmbedMolecule(molecule, parameters) != 0:
            raise LigandPreparationError(
                f"RDKit could not generate a conformer with seed {seed}"
            )

    force_field, energy = _optimize_molecule(molecule)
    return molecule, has_3d_coordinates, force_field, energy


def _metadata_matches(
    molecule: Chem.Mol,
    pubchem_properties: dict[str, Any],
    expected_inchikey: str,
) -> tuple[str, int, float, str]:
    formula = rdMolDescriptors.CalcMolFormula(molecule)
    molecular_weight = float(Descriptors.MolWt(molecule))
    heavy_atom_count = int(molecule.GetNumHeavyAtoms())
    try:
        inchikey = Chem.MolToInchiKey(molecule)
    except (RuntimeError, ValueError) as exc:
        raise LigandPreparationError(
            "RDKit could not calculate an InChIKey for the source structure"
        ) from exc
    if formula != pubchem_properties["molecular_formula"]:
        raise LigandPreparationError(
            "RDKit formula does not match the PubChem formula: "
            f"{formula} != {pubchem_properties['molecular_formula']}"
        )
    if (
        abs(molecular_weight - pubchem_properties["molecular_weight"])
        > pubchem_properties["molecular_weight_tolerance"]
    ):
        raise LigandPreparationError(
            "RDKit molecular weight does not match PubChem's reported precision "
            f"(±{pubchem_properties['molecular_weight_tolerance']} g/mol): "
            f"{molecular_weight} != {pubchem_properties['molecular_weight']}"
        )
    if not inchikey:
        raise LigandPreparationError("RDKit returned an empty InChIKey")
    if inchikey != pubchem_properties["inchikey"]:
        raise LigandPreparationError(
            "SDF InChIKey does not match PubChem for the requested CID: "
            f"{inchikey} != {pubchem_properties['inchikey']}"
        )
    if inchikey != expected_inchikey:
        raise LigandPreparationError(
            f"CID {pubchem_properties['cid']} does not match the configured "
            f"identity for {expected_inchikey}: got {inchikey}"
        )
    if heavy_atom_count <= 0:
        raise LigandPreparationError("RDKit found no heavy atoms")
    return formula, heavy_atom_count, molecular_weight, inchikey


def validate_pdbqt(
    pdbqt_text: str,
    expected_heavy_atom_count: int,
) -> dict[str, Any]:
    """Validate Meeko PDBQT atom fields, chemistry coverage, and torsion tree."""
    atom_ids: set[int] = set()
    atom_types: list[str] = []
    root_atom_ids: set[int] = set()
    branch_pairs: list[tuple[int, int]] = []
    branch_stack: list[tuple[int, int]] = []
    charge_sum = 0.0
    root_open = False
    root_closed = False
    torsion_values: list[int] = []

    for line_number, line in enumerate(pdbqt_text.splitlines(), start=1):
        fields = line.split()
        if not fields:
            continue
        record = fields[0]

        if record == "ROOT":
            if len(fields) != 1 or root_open or root_closed:
                raise LigandPreparationError(
                    f"PDBQT ROOT record on line {line_number} is misplaced"
                )
            root_open = True
            continue

        if record == "ENDROOT":
            if len(fields) != 1 or not root_open or branch_stack:
                raise LigandPreparationError(
                    f"PDBQT ENDROOT record on line {line_number} is misplaced"
                )
            root_open = False
            root_closed = True
            continue

        if record == "BRANCH":
            if not root_closed or root_open or len(fields) != 3:
                raise LigandPreparationError(
                    f"PDBQT BRANCH record on line {line_number} is malformed"
                )
            try:
                pair = (int(fields[1]), int(fields[2]))
            except ValueError as exc:
                raise LigandPreparationError(
                    f"PDBQT BRANCH indices on line {line_number} are invalid"
                ) from exc
            if pair[0] == pair[1]:
                raise LigandPreparationError(
                    f"PDBQT BRANCH on line {line_number} links an atom to itself"
                )
            branch_pairs.append(pair)
            branch_stack.append(pair)
            continue

        if record == "ENDBRANCH":
            if not root_closed or len(fields) != 3 or not branch_stack:
                raise LigandPreparationError(
                    f"PDBQT ENDBRANCH record on line {line_number} is misplaced"
                )
            try:
                pair = (int(fields[1]), int(fields[2]))
            except ValueError as exc:
                raise LigandPreparationError(
                    f"PDBQT ENDBRANCH indices on line {line_number} are invalid"
                ) from exc
            if branch_stack[-1] != pair:
                raise LigandPreparationError(
                    f"PDBQT ENDBRANCH on line {line_number} does not match "
                    "the most recent BRANCH"
                )
            branch_stack.pop()
            continue

        if record == "TORSDOF":
            if not root_closed or root_open or branch_stack or len(fields) != 2:
                raise LigandPreparationError(
                    f"PDBQT TORSDOF record on line {line_number} is malformed"
                )
            try:
                torsion_values.append(int(fields[1]))
            except ValueError as exc:
                raise LigandPreparationError(
                    f"PDBQT TORSDOF value on line {line_number} is invalid"
                ) from exc
            continue

        if record not in {"ATOM", "HETATM"}:
            continue
        if (not root_open and not branch_stack) or root_closed and not branch_stack:
            raise LigandPreparationError(
                f"PDBQT atom record on line {line_number} is outside the torsion tree"
            )
        if len(line) < 78:
            raise LigandPreparationError(
                f"PDBQT atom record on line {line_number} is too short"
            )

        try:
            atom_id = int(line[6:11].strip())
            coordinates = (
                float(line[30:38]),
                float(line[38:46]),
                float(line[46:54]),
            )
            partial_charge = float(line[70:76])
        except ValueError as exc:
            raise LigandPreparationError(
                f"PDBQT atom fields on line {line_number} are invalid"
            ) from exc
        atom_type = line[77:].strip()
        if atom_id <= 0 or atom_id in atom_ids:
            raise LigandPreparationError(
                f"PDBQT atom serial on line {line_number} is invalid or duplicated"
            )
        if not line[12:16].strip():
            raise LigandPreparationError(
                f"PDBQT atom name on line {line_number} is missing"
            )
        if not all(math.isfinite(value) for value in (*coordinates, partial_charge)):
            raise LigandPreparationError(
                f"PDBQT atom coordinates/charge on line {line_number} are non-finite"
            )
        if atom_type not in SUPPORTED_VINA_ATOM_TYPES:
            raise LigandPreparationError(
                f"Unsupported AutoDock/Vina atom type on line {line_number}: "
                f"{atom_type!r}"
            )

        atom_ids.add(atom_id)
        atom_types.append(atom_type)
        if root_open:
            root_atom_ids.add(atom_id)
        charge_sum += partial_charge

    if not atom_ids:
        raise LigandPreparationError("PDBQT contains no valid atom records")
    if not root_closed or not root_atom_ids:
        raise LigandPreparationError("PDBQT must contain one non-empty ROOT/ENDROOT block")
    if branch_stack:
        raise LigandPreparationError("PDBQT torsion tree has unclosed BRANCH records")
    if len(torsion_values) != 1 or torsion_values[0] < 0:
        raise LigandPreparationError("PDBQT must contain one non-negative TORSDOF record")
    if torsion_values[0] != len(branch_pairs):
        raise LigandPreparationError(
            "PDBQT TORSDOF does not match the number of torsion branches"
        )

    branch_children: set[int] = set()
    for parent, child in branch_pairs:
        if parent not in atom_ids or child not in atom_ids:
            raise LigandPreparationError(
                "PDBQT torsion branch refers to an atom serial absent from the file"
            )
        if child in branch_children:
            raise LigandPreparationError(
                "PDBQT torsion tree assigns the same child atom more than once"
            )
        branch_children.add(child)
        if child in root_atom_ids:
            raise LigandPreparationError(
                "PDBQT torsion branch child is already part of the ROOT"
            )
    heavy_atom_count = sum(
        atom_type not in HYDROGEN_VINA_ATOM_TYPES for atom_type in atom_types
    )
    if heavy_atom_count != expected_heavy_atom_count:
        raise LigandPreparationError(
            "PDBQT heavy-atom coverage mismatch: "
            f"expected {expected_heavy_atom_count}, found {heavy_atom_count}"
        )

    return {
        "atom_record_count": len(atom_ids),
        "heavy_atom_count": heavy_atom_count,
        "atom_types": sorted(set(atom_types)),
        "torsion_count": torsion_values[0],
        "net_partial_charge": charge_sum,
    }


def _write_prepared_sdf(
    path: Path,
    molecule: Chem.Mol,
    spec: CompoundSpec,
    force_field: str,
    energy: float,
) -> None:
    molecule.SetProp("_Name", spec.name)
    molecule.SetProp("PUBCHEM_CID", str(spec.pubchem_cid))
    molecule.SetProp("PUBCHEM_INCHIKEY", spec.expected_inchikey)
    molecule.SetProp("GEOMETRY_OPTIMIZATION", force_field)
    molecule.SetProp("FINAL_FORCE_FIELD_ENERGY_KCAL_MOL", f"{energy:.8f}")
    writer = Chem.SDWriter(str(path))
    try:
        writer.write(molecule)
    finally:
        writer.close()


def _backup_files(paths: Sequence[Path], data_dir: Path) -> Path | None:
    existing = [path for path in paths if path.is_file()]
    if not existing:
        return None
    backup_root = data_dir / "backups"
    backup_root.mkdir(parents=True, exist_ok=True)
    backup_name = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    backup_dir = backup_root / backup_name
    counter = 1
    while backup_dir.exists():
        backup_dir = backup_root / f"{backup_name}-{counter}"
        counter += 1
    backup_dir.mkdir()
    for path in existing:
        try:
            relative = path.relative_to(data_dir)
        except ValueError as exc:
            raise ValueError(f"Cannot back up path outside data directory: {path}") from exc
        destination = backup_dir / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, destination)
    return backup_dir


def _atomic_replace(source: Path, destination: Path) -> None:
    os.replace(source, destination)


def _commit_generation(
    staged_to_final: Sequence[tuple[Path, Path]],
    data_dir: Path,
    *,
    backup_paths: Sequence[Path] = (),
    allow_overwrite: bool,
) -> Path | None:
    finals = [final for _, final in staged_to_final]
    existing = [path for path in finals if path.exists()]
    approved_existing = set(backup_paths)
    unexpected_existing = [path for path in existing if path not in approved_existing]
    if unexpected_existing and not allow_overwrite:
        raise FileExistsError(
            "Refusing to overwrite existing outputs: "
            + ", ".join(str(path) for path in unexpected_existing)
        )
    if any(not path.is_file() for path in existing):
        raise LigandPreparationError(
            "An output destination exists but is not a regular file"
        )

    backup_dir = _backup_files(
        list(dict.fromkeys([*backup_paths, *existing])),
        data_dir,
    )
    original_paths = set(existing)
    committed: list[Path] = []
    try:
        for staged, final in staged_to_final:
            final.parent.mkdir(parents=True, exist_ok=True)
            _atomic_replace(staged, final)
            committed.append(final)
    except OSError as exc:
        rollback_errors: list[str] = []
        for final in reversed(committed):
            try:
                if final in original_paths and backup_dir is not None:
                    backup = backup_dir / final.relative_to(data_dir)
                    restore_path = final.with_name(
                        f".{final.name}.restore-{os.getpid()}"
                    )
                    shutil.copy2(backup, restore_path)
                    _atomic_replace(restore_path, final)
                elif final.exists():
                    final.unlink()
            except OSError as rollback_error:
                rollback_errors.append(f"{final}: {rollback_error}")

        message = f"Could not replace prepared generation: {exc}"
        if rollback_errors:
            message += (
                "; rollback was incomplete, recover from "
                f"{backup_dir}: " + "; ".join(rollback_errors)
            )
        else:
            message += "; previous generation restored"
        raise LigandPreparationError(message) from exc
    return backup_dir


def _save_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    temporary_path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    _atomic_replace(temporary_path, path)


def _compound_paths(data_dir: Path, spec: CompoundSpec) -> dict[str, Path]:
    if not spec.name or Path(spec.name).name != spec.name:
        raise ValueError(f"Invalid compound name for an output filename: {spec.name!r}")
    if isinstance(spec.pubchem_cid, bool) or spec.pubchem_cid <= 0:
        raise ValueError("PubChem CID must be a positive integer")
    return {
        "original_sdf": (
            data_dir / "raw" / "ligands"
            / f"{spec.name}_CID_{spec.pubchem_cid}.sdf"
        ),
        "prepared_sdf": (
            data_dir / "prepared"
            / f"{spec.name}_CID_{spec.pubchem_cid}_prepared.sdf"
        ),
        "pdbqt": (
            data_dir / "prepared"
            / f"{spec.name}_CID_{spec.pubchem_cid}.pdbqt"
        ),
    }


def _validate_prepared_files(
    spec: CompoundSpec,
    paths: dict[str, Path],
    expected_formula: str,
    expected_heavy_atom_count: int,
) -> dict[str, Any]:
    original_bytes = paths["original_sdf"].read_bytes()
    original_molecule = _parse_pubchem_sdf(original_bytes)
    prepared_supplier = Chem.SDMolSupplier(
        str(paths["prepared_sdf"]),
        removeHs=False,
        strictParsing=True,
    )
    prepared_molecule = next(iter(prepared_supplier), None)
    if prepared_molecule is None:
        raise LigandPreparationError("RDKit could not parse the prepared SDF")

    for label, molecule in (
        ("source", original_molecule),
        ("prepared", prepared_molecule),
    ):
        formula = rdMolDescriptors.CalcMolFormula(molecule)
        if formula != expected_formula:
            raise LigandPreparationError(
                f"{label} SDF formula mismatch: {formula} != {expected_formula}"
            )
        if molecule.GetNumHeavyAtoms() != expected_heavy_atom_count:
            raise LigandPreparationError(
                f"{label} SDF heavy-atom count mismatch"
            )
        try:
            inchikey = Chem.MolToInchiKey(molecule)
        except (RuntimeError, ValueError) as exc:
            raise LigandPreparationError(
                f"RDKit could not calculate the {label} SDF InChIKey"
            ) from exc
        if inchikey != spec.expected_inchikey:
            raise LigandPreparationError(
                f"{label} SDF chemical identity mismatch: {inchikey}"
            )

    if prepared_molecule.GetNumConformers() != 1:
        raise LigandPreparationError(
            "Prepared SDF must contain exactly one 3D conformer"
        )
    conformer = prepared_molecule.GetConformer()
    if not conformer.Is3D():
        raise LigandPreparationError("Prepared SDF conformer is not marked 3D")
    if any(
        not all(
            math.isfinite(value)
            for value in (
                conformer.GetAtomPosition(index).x,
                conformer.GetAtomPosition(index).y,
                conformer.GetAtomPosition(index).z,
            )
        )
        for index in range(prepared_molecule.GetNumAtoms())
    ):
        raise LigandPreparationError("Prepared SDF contains non-finite coordinates")

    pdbqt_text = paths["pdbqt"].read_text(encoding="utf-8")
    pdbqt_validation = validate_pdbqt(
        pdbqt_text,
        expected_heavy_atom_count,
    )
    return {
        "source_sdf_sha256": hashlib.sha256(original_bytes).hexdigest(),
        "prepared_sdf_sha256": hashlib.sha256(
            paths["prepared_sdf"].read_bytes()
        ).hexdigest(),
        "prepared_pdbqt_sha256": hashlib.sha256(
            paths["pdbqt"].read_bytes()
        ).hexdigest(),
        "pdbqt_validation": pdbqt_validation,
    }


def _prepare_compound_to_paths(
    spec: CompoundSpec,
    data_dir: Path,
    output_paths: dict[str, Path],
    manifest_paths: dict[str, Path],
    *,
    http_get: Callable[..., Any] | None,
    seed: int,
) -> dict[str, Any]:
    get = http_get or requests.get
    source_sdf, record_type = fetch_pubchem_sdf(spec.pubchem_cid, http_get=get)
    source_molecule = _parse_pubchem_sdf(source_sdf)
    pubchem_properties = fetch_pubchem_properties(
        spec.pubchem_cid,
        http_get=get,
    )
    formula, heavy_atom_count, molecular_weight, inchikey = _metadata_matches(
        source_molecule,
        pubchem_properties,
        spec.expected_inchikey,
    )
    prepared_molecule, source_had_3d, force_field, energy = _prepare_geometry(
        source_molecule,
        seed,
    )
    prepared_inchikey = Chem.MolToInchiKey(prepared_molecule)
    if prepared_inchikey != inchikey:
        raise LigandPreparationError(
            "Adding hydrogens or geometry preparation changed the chemical identity"
        )

    setups = MoleculePreparation().prepare(prepared_molecule)
    if len(setups) != 1:
        raise LigandPreparationError(
            f"Meeko produced {len(setups)} setups; exactly one is required"
        )
    pdbqt_text, writer_succeeded, writer_error = PDBQTWriterLegacy.write_string(
        setups[0]
    )
    if not writer_succeeded:
        raise LigandPreparationError(
            f"Meeko PDBQT conversion failed: {writer_error}"
        )
    output_paths["original_sdf"].parent.mkdir(parents=True, exist_ok=True)
    output_paths["prepared_sdf"].parent.mkdir(parents=True, exist_ok=True)
    output_paths["pdbqt"].parent.mkdir(parents=True, exist_ok=True)
    output_paths["original_sdf"].write_bytes(source_sdf)
    _write_prepared_sdf(
        output_paths["prepared_sdf"],
        prepared_molecule,
        spec,
        force_field,
        energy,
    )
    output_paths["pdbqt"].write_text(pdbqt_text, encoding="utf-8")
    checksums = _validate_prepared_files(
        spec,
        output_paths,
        formula,
        heavy_atom_count,
    )

    return {
        "name": spec.name,
        "source": "PubChem",
        "source_identifier": {"type": "CID", "value": spec.pubchem_cid},
        "inchikey": inchikey,
        "pubchem_inchikey": pubchem_properties["inchikey"],
        "structure_identity_verified": True,
        "source_sdf_record_type": record_type,
        "source_sdf_url": (
            f"{PUBCHEM_BASE_URL}/cid/{spec.pubchem_cid}/SDF"
            f"?record_type={record_type}"
        ),
        "pubchem_properties_url": pubchem_properties["source_url"],
        "molecular_formula": formula,
        "molecular_weight_g_mol": molecular_weight,
        "pubchem_molecular_weight_g_mol": pubchem_properties["molecular_weight"],
        "pubchem_molecular_weight_tolerance_g_mol": (
            pubchem_properties["molecular_weight_tolerance"]
        ),
        "heavy_atom_count": heavy_atom_count,
        "files_relative_to_data": {
            key: path.relative_to(data_dir).as_posix()
            for key, path in manifest_paths.items()
        },
        **checksums,
        "preparation": {
            "hydrogens": "explicit hydrogens added with RDKit",
            "chemical_form": "PubChem-recorded chemical form retained",
            "protonation_assumption": (
                "No pH-based protonation-state selection was performed."
            ),
            "tautomer_handling": (
                "No tautomer enumeration was performed; the source tautomer "
                "was retained."
            ),
            "source_had_3d_coordinates": source_had_3d,
            "conformer_generation": (
                "PubChem 3D coordinates retained as starting geometry"
                if source_had_3d
                else f"RDKit ETKDGv3; random seed {seed}"
            ),
            "geometry_optimization": force_field,
            "geometry_optimization_max_iterations": 1000,
            "optimization_fallback_policy": (
                "UFF only when MMFF94s parameters are unavailable"
            ),
            "optimization_converged": True,
            "final_force_field_energy_kcal_mol": energy,
            "pdbqt_preparation": (
                "Meeko MoleculePreparation with default Gasteiger charges"
            ),
        },
        "software": {
            "rdkit": rdBase.rdkitVersion,
            "meeko": importlib.metadata.version("meeko"),
        },
        "experimentally_validated": False,
    }


def prepare_compound(
    spec: CompoundSpec,
    data_dir: str | Path = DEFAULT_DATA_DIR,
    *,
    http_get: Callable[..., Any] | None = None,
    seed: int = CONFORMER_SEED,
) -> dict[str, Any]:
    """Prepare one PubChem structure without running any docking calculation."""
    data_root = Path(data_dir).resolve()
    final_paths = _compound_paths(data_root, spec)
    existing = [path for path in final_paths.values() if path.exists()]
    if existing:
        raise FileExistsError(
            "Refusing to overwrite existing ligand preparation output(s): "
            + ", ".join(str(path) for path in existing)
        )

    with tempfile.TemporaryDirectory(
        prefix=".ligand_prep_stage_",
        dir=data_root,
    ) as temporary_directory:
        stage_root = Path(temporary_directory)
        staged_paths = _compound_paths(stage_root, spec)
        result = _prepare_compound_to_paths(
            spec,
            data_root,
            staged_paths,
            final_paths,
            http_get=http_get,
            seed=seed,
        )
        _commit_generation(
            list(
                (staged_paths[key], final_paths[key])
                for key in ("original_sdf", "prepared_sdf", "pdbqt")
            ),
            data_root,
            allow_overwrite=False,
        )
        return result


def run_preparation(
    data_dir: str | Path = DEFAULT_DATA_DIR,
    *,
    compounds: Sequence[CompoundSpec] = STUDY_COMPOUNDS,
    http_get: Callable[..., Any] | None = None,
    overwrite: bool = False,
) -> dict[str, Any]:
    """Stage, validate, and atomically replace a complete ligand generation."""
    data_root = Path(data_dir).resolve()
    study_manifest_path = data_root / "study_manifest.json"
    preparation_manifest_path = (
        data_root / "prepared" / "ligand_preparation_manifest.json"
    )
    if not study_manifest_path.is_file():
        raise FileNotFoundError(f"Study manifest not found: {study_manifest_path}")

    try:
        original_study_manifest = json.loads(
            study_manifest_path.read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError) as exc:
        raise LigandPreparationError(
            f"Could not read study manifest: {exc}"
        ) from exc
    if not isinstance(original_study_manifest, dict):
        raise LigandPreparationError("Study manifest must be a JSON object")
    study_manifest = copy.deepcopy(original_study_manifest)
    entries = {
        item.get("id"): item
        for item in study_manifest.get("compounds", [])
        if isinstance(item, dict)
    }
    missing_entries = [spec.name for spec in compounds if spec.name not in entries]
    if missing_entries:
        raise LigandPreparationError(
            "Study manifest is missing compound entries: "
            + ", ".join(missing_entries)
        )

    final_paths_by_compound = {
        spec.name: _compound_paths(data_root, spec) for spec in compounds
    }
    generated_final_paths = [preparation_manifest_path]
    for final_paths in final_paths_by_compound.values():
        generated_final_paths.extend(final_paths.values())
    existing_generated_outputs = [
        path for path in generated_final_paths if path.exists()
    ]
    if existing_generated_outputs and not overwrite:
        raise FileExistsError(
            "Outputs already exist. Re-run with --overwrite to back them up "
            "after replacements are validated: "
            + ", ".join(str(path) for path in existing_generated_outputs)
        )

    if preparation_manifest_path.is_file():
        try:
            preparation_manifest = json.loads(
                preparation_manifest_path.read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError) as exc:
            raise LigandPreparationError(
                f"Could not read preparation manifest: {exc}"
            ) from exc
    else:
        preparation_manifest = {
            "manifest_version": 1,
            "source": "PubChem PUG REST",
            "compounds": {},
        }
    if not isinstance(preparation_manifest, dict):
        raise LigandPreparationError(
            "Preparation manifest must be a JSON object"
        )
    if not isinstance(preparation_manifest.get("compounds"), dict):
        raise LigandPreparationError(
            "Preparation manifest compounds must be an object"
        )
    preparation_manifest = copy.deepcopy(preparation_manifest)

    result_entries: list[dict[str, Any]] = []
    staged_to_final: list[tuple[Path, Path]] = []
    with tempfile.TemporaryDirectory(
        prefix=".ligand_prep_generation_",
        dir=data_root,
    ) as temporary_directory:
        stage_root = Path(temporary_directory)
        for spec in compounds:
            final_paths = final_paths_by_compound[spec.name]
            staged_paths = _compound_paths(stage_root, spec)
            try:
                result = _prepare_compound_to_paths(
                    spec,
                    data_root,
                    staged_paths,
                    final_paths,
                    http_get=http_get,
                    seed=CONFORMER_SEED,
                )
            except (
                requests.RequestException,
                LigandPreparationError,
                OSError,
                ValueError,
            ) as exc:
                raise LigandPreparationError(
                    f"Failed to prepare {spec.name} (PubChem CID "
                    f"{spec.pubchem_cid}); no existing outputs or manifests "
                    f"were replaced: {exc}"
                ) from exc

            result["status"] = "prepared"
            result_entries.append(result)
            preparation_manifest["compounds"][spec.name] = result
            study_entry = entries[spec.name]
            study_entry["ligand_path"] = result["files_relative_to_data"]["pdbqt"]
            study_entry["heavy_atom_count"] = result["heavy_atom_count"]
            study_entry["confidence"] = (
                "PubChem structure computationally prepared; "
                "not experimentally validated"
            )
            study_entry["provenance"] = (
                f"PubChem CID {spec.pubchem_cid}; source record and preparation "
                "details are recorded in "
                "prepared/ligand_preparation_manifest.json."
            )
            staged_to_final.extend(
                (staged_paths[key], final_paths[key])
                for key in ("original_sdf", "prepared_sdf", "pdbqt")
            )

        preparation_manifest["manifest_version"] = 1
        preparation_manifest["source"] = "PubChem PUG REST"
        preparation_manifest["chemical_form_assumptions"] = {
            "source_form": "PubChem-recorded chemical form retained",
            "protonation": "No pH-based protonation-state selection performed",
            "tautomers": "No tautomer enumeration; source tautomer retained",
            "experimental_validation": False,
        }
        preparation_manifest["generated_at_utc"] = (
            datetime.now(timezone.utc).isoformat()
        )
        staged_preparation_manifest = (
            stage_root / "prepared" / "ligand_preparation_manifest.json"
        )
        staged_study_manifest = stage_root / "study_manifest.json"
        _save_json(staged_preparation_manifest, preparation_manifest)
        _save_json(staged_study_manifest, study_manifest)
        json.loads(staged_preparation_manifest.read_text(encoding="utf-8"))
        json.loads(staged_study_manifest.read_text(encoding="utf-8"))
        staged_to_final.extend(
            [
                (staged_preparation_manifest, preparation_manifest_path),
                (staged_study_manifest, study_manifest_path),
            ]
        )

        backup_dir = _commit_generation(
            staged_to_final,
            data_root,
            backup_paths=(study_manifest_path,),
            allow_overwrite=overwrite,
        )

    return {
        "data_directory": str(data_root),
        "backup_directory": str(backup_dir) if backup_dir else None,
        "results": result_entries,
        "prepared_count": len(result_entries),
        "failed_count": 0,
        "docking_started": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Retrieve and prepare PubChem ligands for Vina; does not dock."
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=DEFAULT_DATA_DIR,
        help="Backend data directory (default: backend/data)",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Back up existing generated files and the study manifest before replacing",
    )
    args = parser.parse_args()
    try:
        report = run_preparation(args.data_dir, overwrite=args.overwrite)
    except (FileExistsError, FileNotFoundError, LigandPreparationError, OSError) as exc:
        parser.exit(1, f"Preparation failed: {exc}\n")
    print(json.dumps(report, indent=2))
    return 0 if report["failed_count"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
