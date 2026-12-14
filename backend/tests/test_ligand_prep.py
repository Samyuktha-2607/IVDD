import hashlib
import json
from pathlib import Path

import pytest
import requests
from rdkit import Chem

from discdocknet import ligand_prep


FIXTURES = Path(__file__).parent / "fixtures"
ETHANOL_2D_SDF = (FIXTURES / "ethanol_2d.sdf").read_bytes()
ETHANOL_3D_SDF = (FIXTURES / "ethanol_3d.sdf").read_bytes()
ETHANOL_INCHIKEY = "LFQSCWFLJHTTHZ-UHFFFAOYSA-N"
ETHANOL_SPEC = ligand_prep.CompoundSpec("EthanolFixture", 702, ETHANOL_INCHIKEY)


class MockResponse:
    def __init__(self, *, content=b"", payload=None, status_code=200):
        self.content = content
        self._payload = payload
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"HTTP {self.status_code}")

    def json(self):
        return self._payload


def _mock_pubchem(*, record_type="2d", formula="C2H6O", inchikey=ETHANOL_INCHIKEY):
    source_sdf = ETHANOL_3D_SDF if record_type == "3d" else ETHANOL_2D_SDF

    def get(url, timeout):
        if url.endswith("/SDF?record_type=3d"):
            if record_type == "3d":
                return MockResponse(content=source_sdf)
            return MockResponse(status_code=404)
        if url.endswith("/SDF?record_type=2d"):
            return MockResponse(content=source_sdf)
        if url.endswith("/MolecularFormula,MolecularWeight,InChIKey/JSON"):
            return MockResponse(
                payload={
                    "PropertyTable": {
                        "Properties": [
                            {
                                "CID": 702,
                                "MolecularFormula": formula,
                                "MolecularWeight": "46.07",
                                "InChIKey": inchikey,
                            }
                        ]
                    }
                }
            )
        raise AssertionError(f"Unexpected URL: {url}")

    return get


def _atom_record(
    serial,
    *,
    atom_name="C",
    x=0.0,
    y=0.0,
    z=0.0,
    charge=0.0,
    atom_type="C",
):
    line = list(
        "ATOM      1  C   UNL     1       0.176  -1.087   2.742  "
        "1.00  0.00    +0.160 C "
    )
    line[6:11] = f"{serial:5d}"
    line[12:16] = f"{atom_name:<4}"[:4]
    line[30:38] = f"{x:8.3f}"
    line[38:46] = f"{y:8.3f}"
    line[46:54] = f"{z:8.3f}"
    line[70:76] = f"{charge:+6.3f}"
    line[77:79] = f"{atom_type:<2}"[:2]
    return "".join(line)


def _valid_pdbqt(*, with_branch=False):
    atoms = [_atom_record(1)]
    tree = ["ROOT", atoms[0], "ENDROOT"]
    torsdof = 0
    if with_branch:
        tree.extend(
            [
                "BRANCH 1 2",
                _atom_record(2, atom_name="C2", x=1.5),
                "ENDBRANCH 1 2",
            ]
        )
        torsdof = 1
    tree.append(f"TORSDOF {torsdof}")
    return "\n".join(tree) + "\n"


def _write_study_manifest(data_dir, spec=ETHANOL_SPEC):
    data_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = data_dir / "study_manifest.json"
    manifest_path.write_text(
        json.dumps(
            {
                "manifest_version": 1,
                "compounds": [
                    {
                        "id": spec.name,
                        "ligand_path": None,
                        "heavy_atom_count": None,
                        "confidence": "not available",
                        "provenance": "not available",
                    }
                ],
                "targets": [
                    {
                        "id": "FixtureTarget",
                        "site": {
                            "validation_status": "pending_validation",
                            "center": None,
                        },
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    return manifest_path


def _create_old_generation(data_dir, spec=ETHANOL_SPEC):
    manifest_path = _write_study_manifest(data_dir, spec)
    raw_path = (
        data_dir / "raw" / "ligands"
        / f"{spec.name}_CID_{spec.pubchem_cid}.sdf"
    )
    prepared_path = (
        data_dir / "prepared"
        / f"{spec.name}_CID_{spec.pubchem_cid}_prepared.sdf"
    )
    pdbqt_path = (
        data_dir / "prepared" / f"{spec.name}_CID_{spec.pubchem_cid}.pdbqt"
    )
    prep_manifest_path = data_dir / "prepared" / "ligand_preparation_manifest.json"
    for path, content in (
        (raw_path, b"old source record"),
        (prepared_path, b"old prepared record"),
        (pdbqt_path, b"old PDBQT"),
        (prep_manifest_path, b'{"manifest_version":1,"compounds":{}}'),
    ):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)

    paths = (manifest_path, raw_path, prepared_path, pdbqt_path, prep_manifest_path)
    return paths, {path: path.read_bytes() for path in paths}


def test_pubchem_fetch_falls_back_to_2d_sdf():
    record, record_type = ligand_prep.fetch_pubchem_sdf(
        702,
        http_get=_mock_pubchem(record_type="2d"),
    )

    assert record == ETHANOL_2D_SDF
    assert record_type == "2d"


def test_pubchem_fetch_uses_3d_sdf_when_available():
    record, record_type = ligand_prep.fetch_pubchem_sdf(
        702,
        http_get=_mock_pubchem(record_type="3d"),
    )
    molecule = Chem.MolFromMolBlock(record.decode(), removeHs=False)

    assert record == ETHANOL_3D_SDF
    assert record_type == "3d"
    assert molecule.GetConformer().Is3D()


def test_prepare_compound_generates_and_validates_pdbqt_from_local_fixture(tmp_path):
    result = ligand_prep.prepare_compound(
        ETHANOL_SPEC,
        tmp_path,
        http_get=_mock_pubchem(),
    )
    raw_path = tmp_path / result["files_relative_to_data"]["original_sdf"]
    prepared_sdf_path = tmp_path / result["files_relative_to_data"]["prepared_sdf"]
    pdbqt_path = tmp_path / result["files_relative_to_data"]["pdbqt"]

    assert raw_path.read_bytes() == ETHANOL_2D_SDF
    assert result["source_sdf_record_type"] == "2d"
    assert result["molecular_formula"] == "C2H6O"
    assert result["inchikey"] == ETHANOL_INCHIKEY
    assert result["heavy_atom_count"] == 3
    assert result["prepared_sdf_sha256"] == hashlib.sha256(
        prepared_sdf_path.read_bytes()
    ).hexdigest()
    assert result["prepared_pdbqt_sha256"] == hashlib.sha256(
        pdbqt_path.read_bytes()
    ).hexdigest()
    assert result["preparation"]["source_had_3d_coordinates"] is False
    assert result["pdbqt_validation"]["heavy_atom_count"] == 3
    assert result["experimentally_validated"] is False


def test_prepare_compound_retains_pubchem_3d_starting_coordinates(tmp_path):
    result = ligand_prep.prepare_compound(
        ETHANOL_SPEC,
        tmp_path,
        http_get=_mock_pubchem(record_type="3d"),
    )

    assert result["source_sdf_record_type"] == "3d"
    assert result["preparation"]["source_had_3d_coordinates"] is True
    assert result["preparation"]["conformer_generation"] == (
        "PubChem 3D coordinates retained as starting geometry"
    )


def test_validate_pdbqt_checks_atom_types_and_torsion_tree():
    result = ligand_prep.validate_pdbqt(
        _valid_pdbqt(with_branch=True),
        expected_heavy_atom_count=2,
    )

    assert result["atom_record_count"] == 2
    assert result["heavy_atom_count"] == 2
    assert result["atom_types"] == ["C"]
    assert result["torsion_count"] == 1


@pytest.mark.parametrize(
    ("pdbqt", "expected_atoms", "message"),
    [
        (
            f"ROOT\n{_atom_record(1, x=float('nan'))}\nENDROOT\nTORSDOF 0\n",
            1,
            "non-finite",
        ),
        (
            f"ROOT\n{_atom_record(1, charge=float('inf'))}\nENDROOT\nTORSDOF 0\n",
            1,
            "non-finite",
        ),
        (_valid_pdbqt().replace(" C \n", " XX\n"), 1, "Unsupported"),
        (_valid_pdbqt().replace("TORSDOF 0", "TORSDOF 1"), 1, "does not match"),
        (
            _valid_pdbqt(with_branch=True).replace("ENDBRANCH 1 2", "ENDBRANCH 2 1"),
            2,
            "does not match",
        ),
    ],
)
def test_validate_pdbqt_rejects_malformed_records(pdbqt, expected_atoms, message):
    with pytest.raises(ligand_prep.LigandPreparationError, match=message):
        ligand_prep.validate_pdbqt(pdbqt, expected_atoms)


def test_validate_pdbqt_requires_exact_heavy_atom_coverage():
    with pytest.raises(ligand_prep.LigandPreparationError, match="coverage mismatch"):
        ligand_prep.validate_pdbqt(_valid_pdbqt(), expected_heavy_atom_count=2)


def test_pubchem_formula_mismatch_is_rejected():
    molecule = ligand_prep._parse_pubchem_sdf(ETHANOL_2D_SDF)
    properties = {
        "cid": 702,
        "molecular_formula": "C3H8O",
        "molecular_weight": 46.07,
        "inchikey": ETHANOL_INCHIKEY,
    }

    with pytest.raises(ligand_prep.LigandPreparationError, match="formula"):
        ligand_prep._metadata_matches(molecule, properties, ETHANOL_INCHIKEY)


def test_pubchem_identity_mismatch_is_rejected():
    molecule = ligand_prep._parse_pubchem_sdf(ETHANOL_2D_SDF)
    properties = {
        "cid": 702,
        "molecular_formula": "C2H6O",
        "molecular_weight": 46.07,
        "molecular_weight_tolerance": 0.005,
        "inchikey": "VFLDPWHFBUODDF-FCXRPNKRSA-N",
    }

    with pytest.raises(ligand_prep.LigandPreparationError, match="InChIKey"):
        ligand_prep._metadata_matches(molecule, properties, ETHANOL_INCHIKEY)


def test_expected_compound_identity_mismatch_is_rejected():
    molecule = ligand_prep._parse_pubchem_sdf(ETHANOL_2D_SDF)
    properties = {
        "cid": 702,
        "molecular_formula": "C2H6O",
        "molecular_weight": 46.07,
        "molecular_weight_tolerance": 0.005,
        "inchikey": ETHANOL_INCHIKEY,
    }

    with pytest.raises(ligand_prep.LigandPreparationError, match="configured identity"):
        ligand_prep._metadata_matches(
            molecule,
            properties,
            "VFLDPWHFBUODDF-FCXRPNKRSA-N",
        )


def test_run_preparation_updates_manifest_without_changing_sites(tmp_path):
    data_dir = tmp_path / "data"
    manifest_path = _write_study_manifest(data_dir)
    before = json.loads(manifest_path.read_text(encoding="utf-8"))

    report = ligand_prep.run_preparation(
        data_dir,
        compounds=(ETHANOL_SPEC,),
        http_get=_mock_pubchem(),
    )

    updated = json.loads(manifest_path.read_text(encoding="utf-8"))
    prep_manifest = json.loads(
        (data_dir / "prepared" / "ligand_preparation_manifest.json").read_text(
            encoding="utf-8"
        )
    )
    ligand_entry = updated["compounds"][0]
    prepared = prep_manifest["compounds"]["EthanolFixture"]
    assert report["prepared_count"] == 1
    assert report["failed_count"] == 0
    assert report["docking_started"] is False
    assert ligand_entry["ligand_path"] == (
        "prepared/EthanolFixture_CID_702.pdbqt"
    )
    assert ligand_entry["heavy_atom_count"] == 3
    assert updated["targets"] == before["targets"]
    assert prepared["inchikey"] == ETHANOL_INCHIKEY
    assert len(prepared["prepared_sdf_sha256"]) == 64
    assert len(prepared["prepared_pdbqt_sha256"]) == 64
    assert "No pH-based" in prep_manifest["chemical_form_assumptions"]["protonation"]


def test_failed_preparation_during_overwrite_preserves_generation(tmp_path):
    data_dir = tmp_path / "data"
    paths, old_contents = _create_old_generation(data_dir)

    def failed_request(url, timeout):
        return MockResponse(status_code=503)

    with pytest.raises(ligand_prep.LigandPreparationError, match="no existing outputs"):
        ligand_prep.run_preparation(
            data_dir,
            compounds=(ETHANOL_SPEC,),
            http_get=failed_request,
            overwrite=True,
        )

    assert {path: path.read_bytes() for path in paths} == old_contents
    assert not (data_dir / "backups").exists()


def test_failed_validation_during_overwrite_preserves_generation(tmp_path, monkeypatch):
    data_dir = tmp_path / "data"
    paths, old_contents = _create_old_generation(data_dir)

    def invalid_staged_output(*args, **kwargs):
        raise ligand_prep.LigandPreparationError("test validation failure")

    monkeypatch.setattr(ligand_prep, "_validate_prepared_files", invalid_staged_output)
    with pytest.raises(ligand_prep.LigandPreparationError, match="test validation failure"):
        ligand_prep.run_preparation(
            data_dir,
            compounds=(ETHANOL_SPEC,),
            http_get=_mock_pubchem(),
            overwrite=True,
        )

    assert {path: path.read_bytes() for path in paths} == old_contents
    assert not (data_dir / "backups").exists()


def test_successful_overwrite_replaces_only_after_validation_and_backs_up(tmp_path):
    data_dir = tmp_path / "data"
    paths, old_contents = _create_old_generation(data_dir)
    manifest_path, raw_path, prepared_path, pdbqt_path, prep_manifest_path = paths

    report = ligand_prep.run_preparation(
        data_dir,
        compounds=(ETHANOL_SPEC,),
        http_get=_mock_pubchem(),
        overwrite=True,
    )

    backup_dir = Path(report["backup_directory"])
    assert report["prepared_count"] == 1
    assert report["failed_count"] == 0
    for path, previous in old_contents.items():
        assert (backup_dir / path.relative_to(data_dir)).read_bytes() == previous
    assert raw_path.read_bytes() == ETHANOL_2D_SDF
    assert prepared_path.read_bytes() != old_contents[prepared_path]
    assert pdbqt_path.read_bytes() != old_contents[pdbqt_path]
    assert json.loads(prep_manifest_path.read_text(encoding="utf-8"))["compounds"][
        "EthanolFixture"
    ]["inchikey"] == ETHANOL_INCHIKEY
    assert json.loads(manifest_path.read_text(encoding="utf-8"))["targets"] == json.loads(
        old_contents[manifest_path]
    )["targets"]


def test_commit_failure_rolls_back_replaced_outputs_and_manifests(tmp_path, monkeypatch):
    data_dir = tmp_path / "data"
    paths, old_contents = _create_old_generation(data_dir)
    study_manifest_path = paths[0]
    real_replace = ligand_prep._atomic_replace
    injected_failure = False

    def fail_one_replace(source, destination):
        nonlocal injected_failure
        if destination == study_manifest_path and not injected_failure:
            injected_failure = True
            raise OSError("injected replacement error")
        real_replace(source, destination)

    monkeypatch.setattr(ligand_prep, "_atomic_replace", fail_one_replace)
    with pytest.raises(
        ligand_prep.LigandPreparationError,
        match="previous generation restored",
    ):
        ligand_prep.run_preparation(
            data_dir,
            compounds=(ETHANOL_SPEC,),
            http_get=_mock_pubchem(),
            overwrite=True,
        )

    assert {path: path.read_bytes() for path in paths} == old_contents
    assert (data_dir / "backups").is_dir()
