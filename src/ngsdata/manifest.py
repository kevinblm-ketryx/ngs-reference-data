"""Release manifest builder.

Ketryx: SW-DATA-MANIFEST — fulfils RQ-DATA-05 (a release records the exact set
of accessions it contains). The manifest SHA-256 is what goes into the
Configuration item version field of the release's Configuration Item in Ketryx,
so the dataset the models trained on is identified by content, not by a name.
"""

from __future__ import annotations

import hashlib
import json

from .model import Run


def build_manifest(release: str, runs: list[Run]) -> dict:
    entries = [
        {
            "accession": r.accession,
            "isolate_id": r.isolate_id,
            "species": r.species,
            "checksum": hashlib.sha256(r.checksum_seed.encode("utf-8")).hexdigest()[:16],
        }
        for r in sorted(runs, key=lambda r: r.accession)
    ]
    return {"release": release, "entry_count": len(entries), "entries": entries}


def manifest_digest(manifest: dict) -> str:
    """Content hash of the manifest — the Configuration item version."""
    canonical = json.dumps(manifest, sort_keys=True, separators=(",", ":"))
    return "sha256:" + hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:12]


def verify_manifest(manifest: dict, runs: list[Run]) -> list[str]:
    """Re-derive every checksum. Returns the accessions that do not match."""
    expected = {e["accession"]: e["checksum"] for e in manifest["entries"]}
    mismatches = []
    for r in runs:
        want = hashlib.sha256(r.checksum_seed.encode("utf-8")).hexdigest()[:16]
        if expected.get(r.accession) != want:
            mismatches.append(r.accession)
    for accession in expected:
        if accession not in {r.accession for r in runs}:
            mismatches.append(accession)
    return sorted(set(mismatches))
