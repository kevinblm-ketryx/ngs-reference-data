"""The record types the curation pipeline passes around."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Run:
    """One sequencing run of one isolate."""

    accession: str
    isolate_id: str
    species: str
    mean_depth: float
    identity_confirmed: bool
    contamination_fraction: float = 0.0

    @property
    def checksum_seed(self) -> str:
        return f"{self.accession}:{self.isolate_id}:{self.species}"


@dataclass
class Split:
    """A named subset of runs, e.g. train or validation."""

    name: str
    runs: list[Run] = field(default_factory=list)

    @property
    def isolates(self) -> set[str]:
        return {r.isolate_id for r in self.runs}
