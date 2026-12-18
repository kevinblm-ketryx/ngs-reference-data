"""Synthetic submissions for the demo. Deterministic, no network, no real data."""

from __future__ import annotations

SPECIES = [
    "Escherichia coli",
    "Klebsiella pneumoniae",
    "Staphylococcus aureus",
    "Pseudomonas aeruginosa",
    "Enterococcus faecium",
    "Acinetobacter baumannii",
    "Streptococcus pneumoniae",
    "Salmonella enterica",
    "Listeria monocytogenes",
    "Campylobacter jejuni",
]


def load_submissions() -> list[dict]:
    """A small balanced set, plus a few deliberate rejects."""
    submissions: list[dict] = []

    for i, species in enumerate(SPECIES):
        for replicate in range(7):
            isolate = f"ISO-{i:02d}-{replicate:02d}"
            submissions.append(
                {
                    "accession": f"SRR{1000000 + i * 100 + replicate}",
                    "isolate_id": isolate,
                    "species": species,
                    "source_accession": f"GCA_{900000000 + i * 1000 + replicate}",
                    "identity_confirmed": True,
                    "mean_depth": 32.0 + (i * 3 + replicate * 5) % 70,
                    "contamination_fraction": 0.001 * ((i + replicate) % 4),
                }
            )

    # Deliberate rejects, so the QC report has something to explain.
    submissions.append(
        {
            "accession": "SRR9000001",
            "isolate_id": "ISO-90-00",
            "species": "escherichia_coli",
            "source_accession": "GCA_990000001",
            "identity_confirmed": True,
            "mean_depth": 11.4,  # below the 30x floor
        }
    )
    submissions.append(
        {
            "accession": "SRR9000002",
            "isolate_id": "ISO-91-00",
            "species": "Klebsiella pneumoniae",
            "source_accession": "GCA_990000002",
            "identity_confirmed": False,  # unconfirmed identity
            "mean_depth": 54.0,
        }
    )
    submissions.append(
        {
            "accession": "SRR9000003",
            "isolate_id": "ISO-92-00",
            "species": "Staphylococcus aureus",
            "source_accession": "",  # no provenance for the label
            "identity_confirmed": True,
            "mean_depth": 61.0,
        }
    )
    return submissions
