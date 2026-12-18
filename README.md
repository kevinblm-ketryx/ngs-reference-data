# NGS Reference Data

Curation pipeline for the reference genome set used by the
[NGS Analysis Models](https://github.com/kevinblm-ketryx/ngs-analysis-models)
model family.

This repository is the **DataOps** half of the ML Model Subsystem blueprint: it
produces curated, QC'd dataset releases that the model family pins. Each
release is a Configuration Item in the Ketryx project *NGS Reference Data*,
with its manifest SHA-256 in the *Configuration item version* field.

> Demonstration repository. The genomes are synthetic and the species names are
> real organisms used as plausible labels — nothing here is clinical data.

## What the pipeline does

| Module | Ketryx item | Does |
|---|---|---|
| `ingest.py` | `SW-DATA-INGEST` | applies the inclusion criteria: verified species identity, ≥30× mean depth |
| `split.py` | `SW-DATA-SPLIT` | groups runs by isolate, then splits whole isolates so no isolate spans both splits |
| `qc.py` | `SW-DATA-QC` | depth, contamination and taxonomic-balance metrics → `dataset-qc-report.json` |
| `manifest.py` | `SW-DATA-MANIFEST` | per-release accession manifest and its SHA-256 |

## Tests as verification evidence

Each pytest test names the Ketryx **Test Case** it executes, via
`record_property('tested-item-id', ...)`. CI reports the JUnit XML to Ketryx,
so the runs land as automated test executions against those Test Cases rather
than as bare automated tests.

```bash
pip install -e ".[dev]"
pytest --junitxml=test-results/junit.xml
python -m ngsdata.qc --out dataset-qc-report.json
```

## CI

`.github/workflows/ketryx.yml` runs on `workflow_dispatch` with an explicit
`version` input, so every result is pinned to a Ketryx version rather than
resolved from a commit. `build-name: refdata-qc` keeps this suite from
overwriting any other build.
