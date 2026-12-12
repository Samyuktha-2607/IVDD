
"""Ligand/receptor preparation and AutoDock Vina docking."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any


class DockingDependencyError(RuntimeError):
    """Raised when the Vina executable is unavailable."""


def get_vina_version() -> str:
    """Return the version reported by the configured AutoDock Vina executable."""
    vina_executable = Path(
        os.environ.get(
            "VINA_EXECUTABLE",
            r"C:\Vina\vina.exe",
        )
    )
    if not vina_executable.is_file():
        raise DockingDependencyError(
            f"Vina executable not found: {vina_executable}"
        )

    try:
        result = subprocess.run(
            [str(vina_executable), "--version"],
            capture_output=True,
            text=True,
            check=False,
            timeout=30,
        )
    except subprocess.TimeoutExpired as exc:
        raise DockingDependencyError("Vina version query timed out") from exc
    except OSError as exc:
        raise DockingDependencyError(
            f"Could not query Vina version: {exc}"
        ) from exc

    if result.returncode != 0:
        raise DockingDependencyError(
            "Vina version query failed:\n"
            + result.stdout
            + "\n"
            + result.stderr
        )

    version_lines = [
        line.strip()
        for line in (result.stdout + "\n" + result.stderr).splitlines()
        if line.strip()
    ]
    if not version_lines:
        raise DockingDependencyError("Vina returned no version information")
    return version_lines[0]


def run_vina_docking(
    receptor_pdbqt: str,
    ligand_pdbqt: str,
    center: tuple[float, float, float],
    box_size: tuple[float, float, float] = (20.0, 20.0, 20.0),
    exhaustiveness: int = 8,
    seed: int = 0,
    pose_output_path: str | Path | None = None,
) -> list[dict[str, Any]]:
    """Run real Vina docking and return poses with scores."""

    receptor = Path(receptor_pdbqt)
    ligand = Path(ligand_pdbqt)

    if not receptor.is_file():
        raise FileNotFoundError(f"Receptor PDBQT not found: {receptor}")

    if not ligand.is_file():
        raise FileNotFoundError(f"Ligand PDBQT not found: {ligand}")

    if len(center) != 3 or len(box_size) != 3:
        raise ValueError("center and box_size must contain three values")

    if any(size <= 0 for size in box_size):
        raise ValueError("box_size dimensions must be greater than zero")

    if exhaustiveness < 1:
        raise ValueError("exhaustiveness must be at least 1")

    vina_executable = os.environ.get(
        "VINA_EXECUTABLE",
        r"C:\Vina\vina.exe",
    )

    if not Path(vina_executable).is_file():
        raise DockingDependencyError(
            f"Vina executable not found: {vina_executable}"
        )

    with tempfile.TemporaryDirectory(prefix="discdocknet_vina_") as temp_dir:
        output_file = Path(temp_dir) / "docked_poses.pdbqt"

        command = [
            vina_executable,
            "--receptor", str(receptor.resolve()),
            "--ligand", str(ligand.resolve()),
            "--center_x", str(center[0]),
            "--center_y", str(center[1]),
            "--center_z", str(center[2]),
            "--size_x", str(box_size[0]),
            "--size_y", str(box_size[1]),
            "--size_z", str(box_size[2]),
            "--exhaustiveness", str(exhaustiveness),
            "--seed", str(seed),
            "--cpu", "1",
            "--out", str(output_file),
        ]

        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                check=False,
                timeout=3600,
            )
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError("Vina docking timed out after 60 minutes") from exc
        except OSError as exc:
            raise DockingDependencyError(
                f"Could not start Vina executable: {exc}"
            ) from exc

        if result.returncode != 0:
            raise RuntimeError(
                "Vina docking failed:\n"
                + result.stdout
                + "\n"
                + result.stderr
            )

        if not output_file.is_file():
            raise RuntimeError("Vina completed without producing an output file")

        output_text = output_file.read_text(
            encoding="utf-8",
            errors="replace",
        )

        poses: list[dict[str, Any]] = []

        pattern = re.compile(
            r"^REMARK VINA RESULT:\s*"
            r"(-?\d+(?:\.\d+)?)\s+"
            r"(-?\d+(?:\.\d+)?)\s+"
            r"(-?\d+(?:\.\d+)?)",
            re.MULTILINE,
        )

        for index, match in enumerate(pattern.finditer(output_text)):
            poses.append(
                {
                    "rank": index + 1,
                    "affinity_kcal_mol": float(match.group(1)),
                    "rmsd_lb": float(match.group(2)),
                    "rmsd_ub": float(match.group(3)),
                    "model_dependent": True,
                }
            )

        if not poses:
            raise RuntimeError(
                "Vina produced no readable docking poses. "
                "Check the input PDBQT files and Vina output."
            )

        if pose_output_path is not None:
            destination = Path(pose_output_path)
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(output_file, destination)

        return poses

