"""Reconciliation against the SYNTHETIC oracle (independent recursive method).

Control status: synthetic. Real, owner-approved oracles replace this file's data later.
"""

import csv
from pathlib import Path

import pytest

from policy_reserve import prospective_reserve

ORACLE = Path(__file__).parent / "oracles" / "synthetic_reserve_cases.csv"


def _load():
    with ORACLE.open(newline="") as handle:
        return list(csv.DictReader(handle))


@pytest.mark.parametrize("row", _load(), ids=lambda r: r["case_id"])
def test_matches_synthetic_oracle(row):
    qx = [float(q) for q in row["qx"].split(";")]
    actual = prospective_reserve(
        float(row["face"]), qx, float(row["interest"]), float(row["premium"]), int(row["t"])
    )
    assert actual == pytest.approx(float(row["expected"]), abs=1e-6)


def test_oracle_has_cases():
    assert len(_load()) >= 5
