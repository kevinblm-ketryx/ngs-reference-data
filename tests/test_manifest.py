"""TC-DATA-04 — verify the release manifest reproduces the release contents."""

from ngsdata.manifest import build_manifest, manifest_digest, verify_manifest
from tests.conftest import TC_MANIFEST_REPRODUCES


def test_the_manifest_lists_every_accession(record_property, runs):
    record_property("tested-item-id", TC_MANIFEST_REPRODUCES)

    manifest = build_manifest("1.3.0", runs)
    assert manifest["entry_count"] == len(runs)
    assert {e["accession"] for e in manifest["entries"]} == {r.accession for r in runs}


def test_the_manifest_verifies_against_its_runs(record_property, runs):
    record_property("tested-item-id", TC_MANIFEST_REPRODUCES)

    manifest = build_manifest("1.3.0", runs)
    assert verify_manifest(manifest, runs) == []


def test_the_digest_is_stable_and_content_addressed(record_property, runs):
    record_property("tested-item-id", TC_MANIFEST_REPRODUCES)

    manifest = build_manifest("1.3.0", runs)
    assert manifest_digest(manifest) == manifest_digest(build_manifest("1.3.0", runs))
    assert manifest_digest(manifest).startswith("sha256:")


def test_a_dropped_accession_is_detected(record_property, runs):
    """Known-bad: the verification has to notice a changed release."""
    record_property("tested-item-id", TC_MANIFEST_REPRODUCES)

    manifest = build_manifest("1.3.0", runs)
    assert verify_manifest(manifest, runs[:-1]) != []
