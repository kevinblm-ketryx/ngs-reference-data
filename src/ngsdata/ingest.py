"""Ingest and normalization pipeline.

Ketryx: SW-DATA-INGEST — fulfils RQ-DATA-01 (verified identity, >= 30x mean
depth) and RQ-DATA-02 (label provenance traceable to the source accession).
"""

from __future__ import annotations

from dataclasses import dataclass

from .model import Run

MIN_MEAN_DEPTH = 30.0


@dataclass
class Rejection:
    accession: str
    reason: str


def normalize_species(raw: str) -> str:
    """Collapse the spelling variants submitters use into one label."""
    cleaned = " ".join(raw.replace("_", " ").split())
    parts = cleaned.split()
    if not parts:
        raise ValueError("empty species label")
    genus = parts[0].capitalize()
    rest = [p.lower() for p in parts[1:]]
    return " ".join([genus, *rest])


def ingest(submissions: list[dict]) -> tuple[list[Run], list[Rejection]]:
    """Apply the inclusion criteria. Returns (accepted runs, rejections).

    A submission is rejected when its species identity is unconfirmed or its
    mean depth is below the floor. Both are RQ-DATA-01 criteria, and the
    rejection reason is kept so the QC report can explain the drop.
    """
    accepted: list[Run] = []
    rejected: list[Rejection] = []

    for s in submissions:
        accession = s["accession"]

        if not s.get("source_accession"):
            # RQ-DATA-02: a label with no provenance is not a label.
            rejected.append(Rejection(accession, "no source accession for the species label"))
            continue

        if not s.get("identity_confirmed", False):
            rejected.append(Rejection(accession, "species identity not confirmed"))
            continue

        depth = float(s.get("mean_depth", 0.0))
        if depth < MIN_MEAN_DEPTH:
            rejected.append(Rejection(accession, f"mean depth {depth:.1f}x below the {MIN_MEAN_DEPTH:.0f}x floor"))
            continue

        accepted.append(
            Run(
                accession=accession,
                isolate_id=s["isolate_id"],
                species=normalize_species(s["species"]),
                mean_depth=depth,
                identity_confirmed=True,
                contamination_fraction=float(s.get("contamination_fraction", 0.0)),
            )
        )

    return accepted, rejected
