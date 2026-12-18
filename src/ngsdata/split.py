"""Isolate-level deduplication and splitter.

Ketryx: SW-DATA-SPLIT — fulfils RQ-DATA-03 (training and validation splits are
disjoint at isolate level).

The whole point is that the unit of splitting is the ISOLATE, not the run. The
same isolate is often sequenced more than once; splitting by run would put two
runs of one organism on both sides and inflate measured accuracy. That is
RISK-DATA-02.
"""

from __future__ import annotations

import hashlib

from .model import Run, Split


def _isolate_bucket(isolate_id: str, buckets: int = 100) -> int:
    """Deterministic bucket for an isolate, stable across runs and machines."""
    digest = hashlib.sha256(isolate_id.encode("utf-8")).hexdigest()
    return int(digest[:8], 16) % buckets


def split_runs(runs: list[Run], validation_fraction: float = 0.2) -> tuple[Split, Split]:
    """Assign whole isolates to training or validation."""
    if not 0.0 < validation_fraction < 1.0:
        raise ValueError("validation_fraction must be strictly between 0 and 1")

    cutoff = validation_fraction * 100
    train, validation = Split("train"), Split("validation")

    for run in runs:
        if _isolate_bucket(run.isolate_id) < cutoff:
            validation.runs.append(run)
        else:
            train.runs.append(run)

    return train, validation


def shared_isolates(a: Split, b: Split) -> set[str]:
    """Isolates present in both splits. Must always be empty."""
    return a.isolates & b.isolates
