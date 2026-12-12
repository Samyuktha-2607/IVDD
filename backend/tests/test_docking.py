import subprocess
from pathlib import Path

import pytest

from discdocknet.docking import (
    DockingDependencyError,
    get_vina_version,
    run_vina_docking,
)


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


def test_run_vina_docking_saves_pose_file_with_mocked_executable(
    tmp_path,
    monkeypatch,
):
    executable = tmp_path / "vina.exe"
    executable.write_text("", encoding="utf-8")
    receptor = tmp_path / "receptor.pdbqt"
    receptor.write_text("RECEPTOR", encoding="utf-8")
    ligand = tmp_path / "ligand.pdbqt"
    ligand.write_text("LIGAND", encoding="utf-8")
    pose_output = tmp_path / "results" / "poses.pdbqt"
    monkeypatch.setenv("VINA_EXECUTABLE", str(executable))

    def mock_run(command, **_kwargs):
        output_file = Path(command[command.index("--out") + 1])
        output_file.write_text(
            "MODEL 1\nREMARK VINA RESULT: -8.000 0.000 0.000\nENDMDL\n",
            encoding="utf-8",
        )
        return subprocess.CompletedProcess(command, 0, "", "")

    monkeypatch.setattr("discdocknet.docking.subprocess.run", mock_run)

    poses = run_vina_docking(
        str(receptor),
        str(ligand),
        center=(1.0, 2.0, 3.0),
        pose_output_path=pose_output,
    )

    assert poses[0]["affinity_kcal_mol"] == -8.0
    assert "REMARK VINA RESULT: -8.000" in pose_output.read_text(
        encoding="utf-8"
    )


def test_get_vina_version_uses_configured_executable(tmp_path, monkeypatch):
    executable = tmp_path / "vina.exe"
    executable.write_text("", encoding="utf-8")
    monkeypatch.setenv("VINA_EXECUTABLE", str(executable))

    def mock_run(command, **_kwargs):
        return subprocess.CompletedProcess(
            command,
            0,
            "AutoDock Vina 1.2.5\n",
            "",
        )

    monkeypatch.setattr("discdocknet.docking.subprocess.run", mock_run)

    assert get_vina_version() == "AutoDock Vina 1.2.5"
