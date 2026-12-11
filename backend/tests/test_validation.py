import numpy as np
import pytest

from discdocknet.validation import (
    decoy_screening_enrichment,
    kabsch_rmsd,
    stable_seed_values,
)


def test_kabsch_rmsd_is_zero_for_identical_coordinates():
    coordinates = [[0, 0, 0], [1, 0, 0], [0, 1, 0]]
    assert kabsch_rmsd(coordinates, coordinates) == pytest.approx(0.0)


def test_kabsch_rmsd_rejects_wrong_shape():
    with pytest.raises(ValueError):
        kabsch_rmsd([[0, 0, 0]], [[0, 0]])


def test_decoy_enrichment_requires_both_classes():
    with pytest.raises(ValueError):
        decoy_screening_enrichment([-8.0, -7.0], ["active", "active"])


def test_decoy_enrichment_returns_statistics():
    result = decoy_screening_enrichment(
        [-9.0, -8.5, -8.0, -7.5, -7.0, -6.5, -6.0, -5.5, -5.0, -4.5],
        ["active", "active", "decoy", "decoy", "decoy", "decoy",
         "decoy", "decoy", "decoy", "decoy"],
    )
    assert result["top_fraction"] == 0.1


def test_stable_seed_values_are_reproducible():
    assert stable_seed_values(123, 5) == stable_seed_values(123, 5)
