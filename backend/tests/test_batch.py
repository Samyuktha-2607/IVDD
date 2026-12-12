import json
from pathlib import Path

import pytest

from discdocknet import batch


LIGAND_ATOM_RECORD = (
    "ATOM      1  C   UNL     1      54.005  11.990   9.907  "
    "1.00  0.00    +0.160 C \n"
)
RECEPTOR_ATOM_RECORD = (
    "ATOM      1  C   TYR A  83      86.533 -15.639  11.469  "
    "1.00  0.00    +0.243 C \n"
)


def _valid_manifest(tmp_path):
    compounds = []
    for compound_id in batch.EXPECTED_COMPOUNDS:
        ligand_path = tmp_path / "inputs" / f"{compound_id}.pdbqt"
        ligand_path.parent.mkdir(parents=True, exist_ok=True)
        ligand_path.write_text(LIGAND_ATOM_RECORD, encoding="utf-8")
        compounds.append(
            {
                "id": compound_id,
                "ligand_path": f"inputs/{compound_id}.pdbqt",
                "heavy_atom_count": 10,
                "confidence": "test fixture only",
                "provenance": "Synthetic unit-test input; not a study structure.",
            }
        )

    targets = []
    for target_id in batch.EXPECTED_TARGETS:
        receptor_path = tmp_path / "inputs" / f"{target_id}.pdbqt"
        receptor_path.write_text(RECEPTOR_ATOM_RECORD, encoding="utf-8")
        targets.append(
            {
                "id": target_id,
                "receptor_path": f"inputs/{target_id}.pdbqt",
                "confidence": "test fixture only",
                "provenance": "Synthetic unit-test input; not a study structure.",
                "site": {
                    "center": [1.0, 2.0, 3.0],
                    "box_size": [20.0, 20.0, 20.0],
                    "validation_status": "validated",
                    "confidence": "test fixture only",
                    "provenance": "Synthetic unit-test coordinates only.",
                    "evidence": "Synthetic unit-test evidence only.",
                    "references": ["fixture:unit-test-only"],
                },
            }
        )

    manifest_path = tmp_path / "study_manifest.json"
    manifest_path.write_text(
        json.dumps(
            {
                "manifest_version": 1,
                "study_id": "unit-test",
                "compounds": compounds,
                "targets": targets,
            }
        ),
        encoding="utf-8",
    )
    return manifest_path


def _mock_vina(monkeypatch):
    calls = []

    def run_vina_docking(**kwargs):
        calls.append(kwargs)
        Path(kwargs["pose_output_path"]).write_text(
            "MOCKED VINA POSE; NOT A SCIENTIFIC RESULT\n",
            encoding="utf-8",
        )
        return [
            {
                "rank": 1,
                "affinity_kcal_mol": -7.25,
                "rmsd_lb": 0.0,
                "rmsd_ub": 0.0,
                "model_dependent": True,
            }
        ]

    monkeypatch.setattr(batch, "get_vina_version", lambda: "mocked Vina version")
    monkeypatch.setattr(batch, "run_vina_docking", run_vina_docking)
    return calls


def test_batch_generates_25_pairs_and_persists_mocked_results(tmp_path, monkeypatch):
    manifest_path = _valid_manifest(tmp_path)
    calls = _mock_vina(monkeypatch)
    output_dir = tmp_path / "batch-output"

    summary = batch.run_batch(
        manifest_path,
        output_dir,
        exhaustiveness=12,
        seed=2026,
    )

    assert summary["total_combinations"] == 25
    assert summary["counts"]["completed"] == 25
    assert len(calls) == 25
    pair_file = output_dir / "Curcumin__IKBKB.json"
    result = json.loads(pair_file.read_text(encoding="utf-8"))
    assert result["status"] == "completed"
    assert result["software"]["version"] == "mocked Vina version"
    assert result["parameters"] == {
        "exhaustiveness": 12,
        "seed": 2026,
        "cpu": 1,
    }
    assert result["scores"]["best_affinity_kcal_mol"] == -7.25
    assert result["pose_file"] == "Curcumin__IKBKB_poses.pdbqt"
    assert (output_dir / result["pose_file"]).is_file()
    assert (output_dir / "batch_summary.json").is_file()


def test_batch_skips_missing_inputs_and_unvalidated_sites(tmp_path, monkeypatch):
    manifest_path = _valid_manifest(tmp_path)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["compounds"][0]["ligand_path"] = None
    manifest["targets"][0]["receptor_path"] = None
    manifest["targets"][1]["site"]["validation_status"] = "pending_validation"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    calls = _mock_vina(monkeypatch)

    summary = batch.run_batch(manifest_path, tmp_path / "batch-output")

    assert summary["total_combinations"] == 25
    assert summary["counts"]["skipped_missing_inputs"] == 9
    assert summary["counts"]["skipped_unvalidated_site"] == 4
    assert summary["counts"]["completed"] == 12
    assert len(calls) == 12

    missing_pair = json.loads(
        (tmp_path / "batch-output" / "Curcumin__IKBKB.json").read_text(
            encoding="utf-8"
        )
    )
    assert missing_pair["status"] == "skipped_missing_inputs"
    assert "ligand path is not provided" in missing_pair["reason"]
    assert "receptor path is not provided" in missing_pair["reason"]
    unvalidated_pair = json.loads(
        (tmp_path / "batch-output" / "Quercetin__IL1B.json").read_text(
            encoding="utf-8"
        )
    )
    assert unvalidated_pair["status"] == "skipped_unvalidated_site"
    assert "not marked validated" in unvalidated_pair["reason"]


def test_study_manifest_skips_without_calling_vina(tmp_path, monkeypatch):
    def unexpected_call():
        raise AssertionError("Vina must not be queried when no pairs are eligible")

    monkeypatch.setattr(batch, "get_vina_version", unexpected_call)
    monkeypatch.setattr(batch, "run_vina_docking", unexpected_call)

    summary = batch.run_batch(
        output_dir=tmp_path / "batch-output",
    )

    assert summary["total_combinations"] == 25
    assert summary["counts"]["skipped_missing_inputs"] == 24
    assert summary["counts"]["skipped_unvalidated_site"] == 1
    assert summary["counts"]["completed"] == 0
    assert summary["counts"]["failed"] == 0


@pytest.mark.parametrize(
    ("invalid_contents", "reason_fragment"),
    [
        ("", "file is empty"),
        ("not a PDBQT file\n", "contains no ATOM/HETATM records"),
        ("ATOM      1 malformed\n", "atom record on line 1 is too short"),
    ],
)
def test_batch_skips_malformed_ligand_pdbqt(
    tmp_path,
    monkeypatch,
    invalid_contents,
    reason_fragment,
):
    manifest_path = _valid_manifest(tmp_path)
    ligand_path = tmp_path / "inputs" / "Curcumin.pdbqt"
    ligand_path.write_text(invalid_contents, encoding="utf-8")
    calls = _mock_vina(monkeypatch)

    summary = batch.run_batch(manifest_path, tmp_path / "batch-output")

    assert summary["counts"]["skipped_invalid_inputs"] == 5
    assert len(calls) == 20
    result = json.loads(
        (tmp_path / "batch-output" / "Curcumin__MMP13.json").read_text(
            encoding="utf-8"
        )
    )
    assert result["status"] == "skipped_invalid_inputs"
    assert reason_fragment in result["reason"]


def test_batch_skips_malformed_receptor_pdbqt(tmp_path, monkeypatch):
    manifest_path = _valid_manifest(tmp_path)
    receptor_path = tmp_path / "inputs" / "IKBKB.pdbqt"
    receptor_path.write_text("HETATM malformed\n", encoding="utf-8")
    calls = _mock_vina(monkeypatch)

    summary = batch.run_batch(manifest_path, tmp_path / "batch-output")

    assert summary["counts"]["skipped_invalid_inputs"] == 5
    assert len(calls) == 20
    result = json.loads(
        (tmp_path / "batch-output" / "Curcumin__IKBKB.json").read_text(
            encoding="utf-8"
        )
    )
    assert result["status"] == "skipped_invalid_inputs"
    assert "receptor PDBQT atom record on line 1 is too short" in result["reason"]


@pytest.mark.parametrize(
    ("site_change", "reason_fragment"),
    [
        ({"confidence": ""}, "binding-site confidence is missing"),
        ({"provenance": ""}, "binding-site provenance is missing"),
        ({"evidence": ""}, "binding-site evidence is missing"),
        ({"references": []}, "references must contain"),
        ({"center": [1.0, 2.0]}, "center must contain three values"),
        ({"center": [1.0, float("inf"), 3.0]}, "center must contain finite"),
        ({"box_size": [20.0, 0.0, 20.0]}, "dimensions must be greater than zero"),
    ],
)
def test_batch_skips_invalid_site_metadata(
    tmp_path,
    monkeypatch,
    site_change,
    reason_fragment,
):
    manifest_path = _valid_manifest(tmp_path)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["targets"][0]["site"].update(site_change)
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    calls = _mock_vina(monkeypatch)

    summary = batch.run_batch(manifest_path, tmp_path / "batch-output")

    assert summary["counts"]["skipped_unvalidated_site"] == 5
    assert len(calls) == 20
    result = json.loads(
        (tmp_path / "batch-output" / "Curcumin__IKBKB.json").read_text(
            encoding="utf-8"
        )
    )
    assert result["status"] == "skipped_unvalidated_site"
    assert reason_fragment in result["reason"]
    assert "do not establish scientific validity" in result["site_checks_note"]
    if "center" in site_change and any(
        isinstance(value, float) and value == float("inf")
        for value in site_change["center"]
    ):
        assert result["target"]["site"]["center"] == [1.0, None, 3.0]


def test_unexpected_pair_exception_is_recorded_and_summary_is_saved(
    tmp_path,
    monkeypatch,
):
    manifest_path = _valid_manifest(tmp_path)
    calls = []

    def run_vina_docking(**kwargs):
        calls.append(kwargs)
        if (
            kwargs["ligand_pdbqt"].endswith("Curcumin.pdbqt")
            and kwargs["receptor_pdbqt"].endswith("IKBKB.pdbqt")
        ):
            raise TypeError("unexpected mocked docking failure")
        Path(kwargs["pose_output_path"]).write_text(
            "MOCKED VINA POSE; NOT A SCIENTIFIC RESULT\n",
            encoding="utf-8",
        )
        return [
            {
                "rank": 1,
                "affinity_kcal_mol": -7.25,
                "rmsd_lb": 0.0,
                "rmsd_ub": 0.0,
                "model_dependent": True,
            }
        ]

    monkeypatch.setattr(batch, "get_vina_version", lambda: "mocked Vina version")
    monkeypatch.setattr(batch, "run_vina_docking", run_vina_docking)
    output_dir = tmp_path / "batch-output"

    summary = batch.run_batch(manifest_path, output_dir)

    assert len(calls) == 25
    assert summary["counts"]["failed"] == 1
    assert summary["counts"]["completed"] == 24
    assert (output_dir / "batch_summary.json").is_file()
    failed_record = json.loads(
        (output_dir / "Curcumin__IKBKB.json").read_text(encoding="utf-8")
    )
    assert failed_record["status"] == "failed"
    assert "TypeError: unexpected mocked docking failure" in failed_record["reason"]
    assert summary["results"][0]["status"] == "failed"


def test_batch_summary_is_saved_when_a_pair_record_cannot_be_written(
    tmp_path,
    monkeypatch,
):
    manifest_path = _valid_manifest(tmp_path)
    _mock_vina(monkeypatch)
    original_write_json = batch._write_json

    def fail_one_pair_record(path, content):
        if path.name == "Curcumin__IKBKB.json":
            raise OSError("mocked pair-record write failure")
        original_write_json(path, content)

    monkeypatch.setattr(batch, "_write_json", fail_one_pair_record)
    output_dir = tmp_path / "batch-output"

    summary = batch.run_batch(manifest_path, output_dir)

    assert (output_dir / "batch_summary.json").is_file()
    assert summary["counts"]["failed"] == 1
    assert summary["counts"]["completed"] == 24
    assert "mocked pair-record write failure" in summary["result_write_errors"][0]["error"]
    assert summary["results"][0]["status"] == "failed"
