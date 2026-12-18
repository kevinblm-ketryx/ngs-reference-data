"""Shared fixtures.

Each test names the Ketryx Test Case it executes with
`record_property('tested-item-id', ...)`. Ketryx reads that property out of the
JUnit XML and records the run as an automated test execution against that Test
Case — which is what makes it verification evidence rather than a bare
automated test.
"""

import pytest

from ngsdata.fixtures import load_submissions
from ngsdata.ingest import ingest
from ngsdata.split import split_runs

# Ketryx Test Case item IDs, project NGS Reference Data
# (KXPRJ01MA4TZ0F1EXKB7JHK0TXTC1CT).
TC_INCLUSION_CRITERIA = "KXITM1MSY1QW8CC8YSVB5N06P75C84B"  # TC-DATA-01
TC_SPLIT_DISJOINT = "KXITM1YR1R7DADH9Q8VKRVDPJ47QD0G"     # TC-DATA-02
TC_TAXONOMIC_BALANCE = "KXITM2R51YP5D1K9Y4S3H85Y4HEKMPY"  # TC-DATA-03
TC_MANIFEST_REPRODUCES = "KXITM0MMCTHY1J292ZS9Q599DW1PDNC"  # TC-DATA-04


@pytest.fixture(scope="session")
def ingested():
    return ingest(load_submissions())


@pytest.fixture(scope="session")
def runs(ingested):
    return ingested[0]


@pytest.fixture(scope="session")
def rejections(ingested):
    return ingested[1]


@pytest.fixture(scope="session")
def splits(runs):
    return split_runs(runs)
