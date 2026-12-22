"""Net prospective reserve for a level-premium term insurance (synthetic teaching example).

Conventions: the premium is paid at the start of each policy year and the death benefit is
paid at the end of the year of death. ``qx[k]`` is the probability of dying during policy
year ``k + 1`` given the policyholder is alive at the start of that year.
"""

from __future__ import annotations

import math
from collections.abc import Sequence


def _validate(face: float, qx: Sequence[float], i: float, premium: float, t: int) -> None:
    if not math.isfinite(face) or not math.isfinite(premium):
        raise ValueError("face and premium must be finite")
    if face < 0:
        raise ValueError("face must be non-negative")
    if premium < 0:
        raise ValueError("premium must be non-negative")
    if not math.isfinite(i):
        raise ValueError("interest rate must be finite")
    if i <= -1:
        raise ValueError("interest rate must be greater than -1")
    if len(qx) == 0:
        raise ValueError("qx must not be empty")
    if any(math.isnan(q) for q in qx):
        raise ValueError("qx must not contain NaN")
    if any(q < 0 or q > 1 for q in qx):
        raise ValueError("each qx must be between 0 and 1")
    if not 0 <= t <= len(qx):
        raise ValueError("t must be between 0 and len(qx)")


def prospective_reserve(
    face: float, qx: Sequence[float], i: float, premium: float, t: int
) -> float:
    """Return the reserve at the end of policy year ``t``.

    Reserve = present value of future benefits - present value of future premiums.
    """
    _validate(face, qx, i, premium, t)
    v = 1.0 / (1.0 + i)
    alive = 1.0
    apv_benefits = 0.0
    apv_premiums = 0.0
    for k in range(t, len(qx)):
        apv_premiums += premium * alive * v ** (k - t)
        apv_benefits += face * alive * qx[k] * v ** (k - t + 1)
        alive *= 1.0 - qx[k]
    return apv_benefits - apv_premiums
