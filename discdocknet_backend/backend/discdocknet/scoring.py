"""ligand efficiency, z-scores, consensus ranking."""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping, Sequence
from typing import Any


def ligand_efficiency(binding_affinity_kcal_mol: float, heavy_atom_count: int) -> float:
    """Return kcal/mol per heavy atom; never infer activity from this estimate."""
    if heavy_atom_count <= 0:
        raise ValueError("heavy_atom_count must be greater than zero")
    if not math.isfinite(binding_affinity_kcal_mol):
        raise ValueError("binding_affinity_kcal_mol must be finite")
    return float(binding_affinity_kcal_mol) / float(heavy_atom_count)


def z_scores(values: Sequence[float]) -> list[float]:
    """Compute population z-scores for a panel of observed values."""
    if not values:
        return []
    numbers = [float(value) for value in values]
    if not all(math.isfinite(value) for value in numbers):
        raise ValueError("values must contain only finite numbers")
    mean = sum(numbers) / len(numbers)
    variance = sum((value - mean) ** 2 for value in numbers) / len(numbers)
    if variance == 0:
        return [0.0] * len(numbers)
    standard_deviation = math.sqrt(variance)
    return [(value - mean) / standard_deviation for value in numbers]


def consensus_ranking(
    scores_by_target: Mapping[str, Mapping[str, float]],
) -> dict[str, dict[str, Any]]:
    """Rank ligands separately within each target and summarize ranks."""
    if not scores_by_target:
        return {}

    target_results: dict[str, dict[str, Any]] = {}
    ligand_ranks: dict[str, list[float]] = {}

    for target, ligand_scores in scores_by_target.items():
        if not ligand_scores:
            target_results[target] = {}
            continue
        finite_scores = {}
        for ligand, score in ligand_scores.items():
            score = float(score)
            if not math.isfinite(score):
                raise ValueError(f"score for {ligand} in {target} must be finite")
            finite_scores[ligand] = score

        # Vina-style energies: lower (more negative) is numerically better.
        ordered = sorted(finite_scores, key=finite_scores.get)
        ranks = {ligand: rank for rank, ligand in enumerate(ordered, start=1)}
        target_results[target] = {
            ligand: {"score": finite_scores[ligand], "rank": ranks[ligand]}
            for ligand in ordered
        }
        for ligand, rank in ranks.items():
            ligand_ranks.setdefault(ligand, []).append(float(rank))

    overall = [
        {
            "ligand": ligand,
            "mean_rank": sum(ranks) / len(ranks),
            "target_count": len(ranks),
        }
        for ligand, ranks in ligand_ranks.items()
    ]
    overall.sort(key=lambda item: (-item["target_count"], item["mean_rank"], item["ligand"]))
    return {"targets": target_results, "consensus": overall}
