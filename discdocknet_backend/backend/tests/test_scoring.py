import math

import pytest

from discdocknet.scoring import consensus_ranking, ligand_efficiency, z_scores


def test_ligand_efficiency():
    assert ligand_efficiency(-7.5, 15) == pytest.approx(-0.5)


def test_ligand_efficiency_rejects_invalid_atom_count():
    with pytest.raises(ValueError):
        ligand_efficiency(-7.0, 0)


def test_z_scores_are_zero_for_constant_values():
    assert z_scores([4.0, 4.0, 4.0]) == [0.0, 0.0, 0.0]


def test_z_scores_reject_non_finite_values():
    with pytest.raises(ValueError):
        z_scores([math.nan])


def test_consensus_ranking_is_per_target():
    result = consensus_ranking(
        {
            "target-a": {"ligand-a": -8.0, "ligand-b": -7.0},
            "target-b": {"ligand-a": -6.0, "ligand-b": -9.0},
        }
    )
    assert result["targets"]["target-a"]["ligand-a"]["rank"] == 1
    assert result["targets"]["target-b"]["ligand-b"]["rank"] == 1
    assert result["consensus"][0]["ligand"] in {"ligand-a", "ligand-b"}
