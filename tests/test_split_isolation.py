"""TC-DATA-02 — verify training and validation splits share no isolate."""

from ngsdata.model import Run
from ngsdata.split import shared_isolates, split_runs
from tests.conftest import TC_SPLIT_DISJOINT


def test_splits_share_no_isolate(record_property, splits):
    record_property("tested-item-id", TC_SPLIT_DISJOINT)

    train, validation = splits
    overlap = shared_isolates(train, validation)
    assert overlap == set(), f"isolates leaked across the split boundary: {sorted(overlap)}"


def test_every_run_of_one_isolate_lands_on_the_same_side(record_property):
    """Re-sequencing runs of one isolate must not be separated."""
    record_property("tested-item-id", TC_SPLIT_DISJOINT)

    runs = [
        Run(f"SRR{i}", "ISO-SHARED", "Escherichia coli", 50.0, True)
        for i in range(6)
    ]
    train, validation = split_runs(runs)
    assert not (train.runs and validation.runs), (
        "one isolate's runs were split across both sides"
    )


def test_the_split_is_deterministic(record_property, runs):
    record_property("tested-item-id", TC_SPLIT_DISJOINT)

    first = split_runs(runs)[1].isolates
    second = split_runs(runs)[1].isolates
    assert first == second
