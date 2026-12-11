"""ligand/receptor prep and AutoDock Vina docking."""

from __future__ import annotations

import random
from pathlib import Path
from typing import Any


class DockingDependencyError(RuntimeError):
    """Raised when a requested docking backend is unavailable."""


def run_vina_docking(
    receptor_pdbqt: str,
    ligand_pdbqt: str,
    center: tuple[float, float, float],
    box_size: tuple[float, float, float] = (20.0, 20.0, 20.0),
    exhaustiveness: int = 8,
    seed: int = 0,
) -> list[dict[str, Any]]:
    """Run a real Vina docking calculation and return poses with scores."""
    receptor = Path(receptor_pdbqt)
    ligand = Path(ligand_pdbqt)
    if not receptor.is_file():
        raise FileNotFoundError(f"Receptor PDBQT not found: {receptor}")
    if not ligand.is_file():
        raise FileNotFoundError(f"Ligand PDBQT not found: {ligand}")
    if any(size <= 0 for size in box_size):
        raise ValueError("box_size dimensions must be greater than zero")

    try:
        from vina import Vina
    except ImportError as exc:
        raise DockingDependencyError(
            "The 'vina' package is required to run molecular docking."
        ) from exc

    vina = Vina(sf_name="vina", cpu=1, seed=seed)
    vina.set_receptor(str(receptor))
    vina.set_ligand_from_file(str(ligand))
    vina.compute_vina_maps(center=center, box_size=box_size)
    vina.dock(exhaustiveness=max(1, exhaustiveness))

    energies = vina.energies()
    poses = []
    for index, row in enumerate(energies):
        affinity = float(row[0])
        poses.append(
            {
                "rank": index + 1,
                "affinity_kcal_mol": affinity,
                "rmsd_lb": float(row[1]),
                "rmsd_ub": float(row[2]),
                "model_dependent": True,
            }
        )
    return poses
