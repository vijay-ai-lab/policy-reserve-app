import pytest

from policy_reserve import prospective_reserve


def test_ac8_1_rejects_nan_interest_rate():
    with pytest.raises(ValueError):
        prospective_reserve(1.0, [0.01], float("nan"), 1.0, 0)


def test_ac8_2_rejects_infinite_interest_rate():
    with pytest.raises(ValueError):
        prospective_reserve(1.0, [0.01], float("inf"), 1.0, 0)


def test_ac8_3_rejects_nan_in_qx():
    with pytest.raises(ValueError):
        prospective_reserve(1.0, [0.01, float("nan")], 0.03, 1.0, 0)
