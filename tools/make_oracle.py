"""Generate the SYNTHETIC reserve oracle using an independent method.

The application uses the prospective method (present values). This script uses the
recursive method, so the two computations do not share code. The output is synthetic
test data only and must never be promoted to an enforced oracle for real changes.
"""

from __future__ import annotations

import csv
from pathlib import Path

CASES = [
    # case_id, face, interest, premium, qx list, t
    ("issue_level", 100000, 0.03, 1500.0, [0.01, 0.02, 0.03], 0),
    ("mid_term", 100000, 0.03, 1500.0, [0.01, 0.02, 0.03], 1),
    ("at_expiry", 100000, 0.03, 1500.0, [0.01, 0.02, 0.03], 3),
    ("zero_interest", 50000, 0.0, 800.0, [0.005, 0.01, 0.015, 0.02], 2),
    ("zero_mortality", 75000, 0.04, 500.0, [0.0, 0.0, 0.0], 1),
    ("certain_death_first_year", 10000, 0.05, 0.0, [1.0, 0.5], 0),
    ("zero_premium", 20000, 0.02, 0.0, [0.02, 0.03, 0.04, 0.05], 1),
    ("long_term", 250000, 0.035, 2100.0, [0.002 * (1.08**k) for k in range(30)], 10),
    ("tiny_face", 1, 0.03, 0.01, [0.01, 0.02], 0),
]


def reserve_recursive(face: float, qx: list[float], i: float, premium: float, t: int) -> float:
    # (V_k + P)(1 + i) = q_k * face + (1 - q_k) * V_{k+1},  V_n = 0
    value = 0.0
    for k in range(len(qx) - 1, t - 1, -1):
        value = (qx[k] * face + (1 - qx[k]) * value) / (1 + i) - premium
    return value


def main() -> None:
    out = Path(__file__).resolve().parents[1] / "tests" / "oracles" / "synthetic_reserve_cases.csv"
    with out.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["case_id", "face", "interest", "premium", "qx", "t", "expected"])
        for case_id, face, interest, premium, qx, t in CASES:
            expected = reserve_recursive(face, qx, interest, premium, t)
            writer.writerow(
                [case_id, face, interest, premium, ";".join(repr(q) for q in qx), t, repr(expected)]
            )
    print(f"wrote {out}")


if __name__ == "__main__":
    main()

# drill 1797966100
