import pytest

from discdocknet.docking import DockingDependencyError, run_vina_docking


def test_run_vina_docking_checks_receptor_file(tmp_path):
    ligand = tmp_path / "ligand.pdbqt"
    ligand.write_text("LIGAND", encoding="utf-8")
    missing_receptor = tmp_path / "missing.pdbqt"

    try:
        run_vina_docking(
            str(missing_receptor),
            str(ligand),
            center=(0.0, 0.0, 0.0),
        )
    except FileNotFoundError:
        pass
    else:
        pytest.fail("Expected missing receptor to raise FileNotFoundError")
