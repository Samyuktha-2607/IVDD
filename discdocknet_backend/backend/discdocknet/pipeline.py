"""runs docking across the target panel and combines results."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from .docking import run_vina_docking
from .scoring import consensus_ranking, ligand_efficiency


def run_target_panel(
    ligands: Mapping[str, str],
    targets: Mapping[str, dict[str, Any]],
    exhaustiveness: int = 8,
    seed: int = 0,
) -> dict[str, Any]:
    """Run real docking jobs for a supplied ligand and receptor panel."""
    if not ligands:
        raise ValueError("ligands must not be empty")
    if not targets:
        raise ValueError("targets must not be empty")

    results: dict[str, dict[str, Any]] = {}
    scores_by_target: dict[str, dict[str, float]] = {}

    for target_name, target_config in targets.items():
        receptor = target_config.get("receptor")
        center = target_config.get("center")
        box_size = target_config.get("box_size", (20.0, 20.0, 20.0))
        if not receptor or center is None:
            raise ValueError(f"Target {target_name} requires receptor and center")
        if not isinstance(center, (tuple, list)) or len(center) != 3:
            raise ValueError(f"Target {target_name} center must contain three coordinates")

        target_ligands: dict[str, Any] = {}
        target_scores: dict[str, float] = {}
        for ligand_name, ligand_pdbqt in ligands.items():
            poses = run_vina_docking(
                receptor_pdbqt=receptor,
                ligand_pdbqt=ligand_pdbqt,
                center=(float(center[0]), float(center[1]), float(center[2]),
                        ),
                box_size=tuple(float(value) for value in box_size),
                exhaustiveness=exhaustiveness,
                seed=seed,
            )
            if not poses:
                raise RuntimeError(f"Vina returned no poses for {ligand_name} against {target_name}")
            best_affinity = poses[0]["affinity_kcal_mol"]
            heavy_atoms = target_config.get("ligand_heavy_atoms", {}).get(ligand_name)
            efficiency = (
                ligand_efficiency(best_affinity, int(heavy_atoms))
                if heavy_atoms is not None
                else None
            )
            target_ligands[ligand_name] = {
                "poses": poses,
                "best_affinity_kcal_mol": best_affinity,
                "ligand_efficiency": efficiency,
                "target_confidence": target_config.get("confidence_tag", "not provided"),
            }
            target_scores[ligand_name] = best_affinity

        results[target_name] = target_ligands
        scores_by_target[target_name] = target_scores

    return {
        "targets": results,
        "consensus": consensus_ranking(scores_by_target),
        "disclaimer": (
            "Docking scores are model-dependent estimates and do not establish "
            "pharmacological activity. Hypothesis-generating only."
        ),
    }
