"""TC-DATA-03 — verify taxonomic balance against the 15 percent ceiling."""

from ngsdata.model import Run
from ngsdata.qc import MAX_SPECIES_SHARE, over_represented, species_shares
from tests.conftest import TC_TAXONOMIC_BALANCE


def test_no_species_exceeds_the_balance_ceiling(record_property, runs):
    record_property("tested-item-id", TC_TAXONOMIC_BALANCE)

    breaches = over_represented(runs)
    assert breaches == {}, f"species above the {MAX_SPECIES_SHARE:.0%} ceiling: {breaches}"


def test_the_shares_sum_to_one(record_property, runs):
    record_property("tested-item-id", TC_TAXONOMIC_BALANCE)

    assert abs(sum(species_shares(runs).values()) - 1.0) < 1e-9


def test_an_unbalanced_set_is_caught(record_property):
    """Known-bad: prove the ceiling actually bites."""
    record_property("tested-item-id", TC_TAXONOMIC_BALANCE)

    skewed = [Run(f"A{i}", f"I{i}", "Escherichia coli", 50.0, True) for i in range(9)]
    skewed.append(Run("B0", "J0", "Listeria monocytogenes", 50.0, True))

    breaches = over_represented(skewed)
    assert "Escherichia coli" in breaches
    assert breaches["Escherichia coli"] > MAX_SPECIES_SHARE
