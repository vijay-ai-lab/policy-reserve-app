"""Post-deploy smoke check: run after installing the built wheel in a clean environment."""

from __future__ import annotations

import sys

from policy_reserve import prospective_reserve


def main() -> int:
    qx = [0.01, 0.02, 0.03]
    i = 0.03
    face = 100_000.0
    benefits = prospective_reserve(face, qx, i, 0.0, 0)
    annuity = -prospective_reserve(0.0, qx, i, 1.0, 0)
    level_premium = benefits / annuity
    checks = {
        "reserve at issue is zero at the equivalence premium": abs(
            prospective_reserve(face, qx, i, level_premium, 0)
        )
        < 1e-6,
        "reserve at expiry is zero": prospective_reserve(face, qx, i, level_premium, len(qx))
        == 0.0,
    }
    failed = [name for name, ok in checks.items() if not ok]
    for name in failed:
        print(f"SMOKE FAIL: {name}")
    if not failed:
        print("SMOKE OK")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
