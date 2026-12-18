"""QC metrics reporter.

Ketryx: SW-DATA-QC — fulfils RQ-DATA-04 (no species above 15 percent of the
set). Writes dataset-qc-report.json, which is the build document the Ketryx
project tracks: release approval is blocked until it has been uploaded.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from .model import Run, Split

MAX_SPECIES_SHARE = 0.15


def species_shares(runs: list[Run]) -> dict[str, float]:
    if not runs:
        return {}
    counts = Counter(r.species for r in runs)
    total = sum(counts.values())
    return {species: n / total for species, n in counts.items()}


def over_represented(runs: list[Run], ceiling: float = MAX_SPECIES_SHARE) -> dict[str, float]:
    """Species above the balance ceiling. Empty means RQ-DATA-04 holds."""
    return {s: share for s, share in species_shares(runs).items() if share > ceiling}


def build_report(train: Split, validation: Split, rejections: list) -> dict:
    all_runs = train.runs + validation.runs
    shares = species_shares(all_runs)
    breaches = over_represented(all_runs)

    return {
        "release": "1.3.0",
        "runs": {
            "total": len(all_runs),
            "train": len(train.runs),
            "validation": len(validation.runs),
            "rejected": len(rejections),
        },
        "isolates": {
            "train": len(train.isolates),
            "validation": len(validation.isolates),
            "shared": len(train.isolates & validation.isolates),
        },
        "depth": {
            "min_mean_depth": min((r.mean_depth for r in all_runs), default=0.0),
            "median_mean_depth": sorted(r.mean_depth for r in all_runs)[len(all_runs) // 2]
            if all_runs
            else 0.0,
        },
        "taxonomic_balance": {
            "ceiling": MAX_SPECIES_SHARE,
            "species_count": len(shares),
            "max_share": max(shares.values(), default=0.0),
            "over_represented": breaches,
        },
        "verdict": "PASS" if not breaches and not (train.isolates & validation.isolates) else "FAIL",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Write the dataset QC report")
    parser.add_argument("--out", default="dataset-qc-report.json")
    args = parser.parse_args()

    from .fixtures import load_submissions
    from .ingest import ingest
    from .split import split_runs

    runs, rejections = ingest(load_submissions())
    train, validation = split_runs(runs)
    report = build_report(train, validation, rejections)

    Path(args.out).write_text(json.dumps(report, indent=2) + "\n")
    print(f"{args.out}: {report['verdict']} — {report['runs']['total']} runs, "
          f"{report['taxonomic_balance']['species_count']} species, "
          f"max share {report['taxonomic_balance']['max_share']:.1%}")
    return 0 if report["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
