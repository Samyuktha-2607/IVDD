"""redocking RMSD, decoy screening, seed reproducibility."""

from __future__ import annotations

import random
from typing import Iterable, Sequence

import numpy as np


def kabsch_rmsd(reference: Sequence[Sequence[float]], fitted: Sequence[Sequence[float]]) -> float:
    """Calculate RMSD after optimal rigid-body rotation, with no scaling."""
    reference_array = np.asarray(reference, dtype=float)
    fitted_array = np.asarray(fitted, dtype=float)
    if reference_array.shape != fitted_array.shape:
        raise ValueError("reference and fitted coordinates must have the same shape")
    if reference_array.ndim != 2 or reference_array.shape[1] != 3 or len(reference_array) == 0:
        raise ValueError("coordinates must be a non-empty Nx3 array")
    if not np.isfinite(reference_array).all() or not np.isfinite(fitted_array).all():
        raise ValueError("coordinates must contain only finite values")

    reference_centered = reference_array - reference_array.mean(axis=0)
    fitted_centered = fitted_array - fitted_array.mean(axis=0)
    covariance = fitted_centered.T @ reference_centered
    left, _, right_t = np.linalg.svd(covariance)
    rotation = left @ right_t
    if np.linalg.det(rotation) < 0:
        left[:, -1] *= -1
        rotation = left @ right_t
    aligned = fitted_centered @ rotation
    difference = aligned - reference_centered
    return float(np.sqrt(np.mean(np.sum(difference * difference, axis=1))))


def decoy_screening_enrichment(
    scores: Iterable[float],
    labels: Iterable[str],
) -> dict[str, float]:
    """Compute simple enrichment statistics; 'active' and 'decoy' must be explicit."""
    score_list = [float(score) for score in scores]
    label_list = [str(label).lower() for label in labels]
    if len(score_list) != len(label_list) or not score_list:
        raise ValueError("scores and labels must be non-empty and the same length")
    if not set(label_list).issubset({"active", "decoy"}):
        raise ValueError("labels must contain only 'active' or 'decoy'")

    active_count = sum(label == "active" for label in label_list)
    decoy_count = sum(label == "decoy" for label in label_list)
    if active_count == 0 or decoy_count == 0:
        raise ValueError("at least one active and one decoy are required")

    ranked = sorted(zip(score_list, label_list), key=lambda item: item[0])
    cutoff = max(1, len(ranked) // 10)
    selected = ranked[:cutoff]
    selected_active = sum(label == "active" for _, label in selected)
    enrichment = (selected_active / active_count) / (cutoff / len(ranked))
    return {
        "top_fraction": cutoff / len(ranked),
        "enrichment_factor": float(enrichment),
        "selected_active_count": float(selected_active),
    }


def stable_seed_values(seed: int, count: int) -> list[int]:
    """Generate a reproducible integer seed sequence for validation runs."""
    if count < 0:
        raise ValueError("count must not be negative")
    generator = random.Random(seed)
    return [generator.randrange(0, 2**32) for _ in range(count)]
