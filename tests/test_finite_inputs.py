import pytest

from policy_reserve import prospective_reserve


def test_ac2_1_rejects_nan_face():
    with pytest.raises(ValueError):
        prospective_reserve(float("nan"), [0.01], 0.03, 1.0, 0)


def test_ac2_2_rejects_infinite_premium():
    with pytest.raises(ValueError):
        prospective_reserve(1.0, [0.01], 0.03, float("inf"), 0)
