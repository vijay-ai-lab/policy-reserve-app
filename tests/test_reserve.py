import pytest

from policy_reserve import prospective_reserve


def test_reserve_is_zero_at_expiry():
    assert prospective_reserve(100000, [0.01, 0.02, 0.03], 0.03, 1500.0, 3) == 0.0


def test_zero_premium_reserve_is_benefit_present_value():
    # one year, certain death, 5% interest: PV of 10,000 paid at year end
    assert prospective_reserve(10000, [1.0], 0.05, 0.0, 0) == pytest.approx(10000 / 1.05)


def test_higher_premium_lowers_reserve():
    low = prospective_reserve(100000, [0.01, 0.02, 0.03], 0.03, 1000.0, 1)
    high = prospective_reserve(100000, [0.01, 0.02, 0.03], 0.03, 2000.0, 1)
    assert high < low


@pytest.mark.parametrize(
    "kwargs",
    [
        {"face": -1, "qx": [0.1], "i": 0.03, "premium": 1.0, "t": 0},
        {"face": 1, "qx": [0.1], "i": 0.03, "premium": -1.0, "t": 0},
        {"face": 1, "qx": [0.1], "i": -1.0, "premium": 1.0, "t": 0},
        {"face": 1, "qx": [], "i": 0.03, "premium": 1.0, "t": 0},
        {"face": 1, "qx": [1.2], "i": 0.03, "premium": 1.0, "t": 0},
        {"face": 1, "qx": [0.1], "i": 0.03, "premium": 1.0, "t": 2},
        {"face": 1, "qx": [0.1], "i": 0.03, "premium": 1.0, "t": -1},
    ],
)
def test_invalid_inputs_are_rejected(kwargs):
    with pytest.raises(ValueError):
        prospective_reserve(**kwargs)
