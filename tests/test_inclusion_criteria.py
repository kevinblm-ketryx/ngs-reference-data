"""TC-DATA-01 — verify depth and species identity of every included genome."""

from ngsdata.ingest import MIN_MEAN_DEPTH, ingest, normalize_species
from tests.conftest import TC_INCLUSION_CRITERIA


def test_every_included_run_meets_the_inclusion_criteria(record_property, runs):
    record_property("tested-item-id", TC_INCLUSION_CRITERIA)

    assert runs, "the reference set must not be empty"
    for run in runs:
        assert run.identity_confirmed, f"{run.accession} has an unconfirmed species identity"
        assert run.mean_depth >= MIN_MEAN_DEPTH, (
            f"{run.accession} has mean depth {run.mean_depth:.1f}x, below the "
            f"{MIN_MEAN_DEPTH:.0f}x floor"
        )


def test_submissions_failing_the_criteria_are_rejected_with_a_reason(record_property, rejections):
    """The known-bad half: a check nobody can see fail is not a check."""
    record_property("tested-item-id", TC_INCLUSION_CRITERIA)

    reasons = {r.accession: r.reason for r in rejections}
    assert "SRR9000001" in reasons and "below" in reasons["SRR9000001"]
    assert "SRR9000002" in reasons and "identity" in reasons["SRR9000002"]
    assert "SRR9000003" in reasons and "source accession" in reasons["SRR9000003"]


def test_species_labels_are_normalized_to_one_spelling(record_property):
    record_property("tested-item-id", TC_INCLUSION_CRITERIA)

    assert normalize_species("escherichia_coli") == "Escherichia coli"
    assert normalize_species("  KLEBSIELLA   PNEUMONIAE ") == "Klebsiella pneumoniae"


def test_a_submission_without_provenance_never_reaches_the_set(record_property):
    record_property("tested-item-id", TC_INCLUSION_CRITERIA)

    accepted, rejected = ingest(
        [
            {
                "accession": "SRR123",
                "isolate_id": "ISO-X",
                "species": "Escherichia coli",
                "source_accession": "",
                "identity_confirmed": True,
                "mean_depth": 90.0,
            }
        ]
    )
    assert accepted == []
    assert len(rejected) == 1
