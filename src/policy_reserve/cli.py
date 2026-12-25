"""Read and check a CSV file of policies: ``python -m policy_reserve.cli policies.csv``.

This only parses the file. Range checks on the values stay in ``reserve.py``.
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any, NamedTuple


class PolicyRecord(NamedTuple):
    policy_id: str
    face: float
    interest: float
    premium: float
    qx: list[float]
    t: int


def _parse_qx(text: str) -> list[float]:
    return [float(part) for part in text.split(";")]


_PARSERS: dict[str, Callable[[str], Any]] = {
    "face": float,
    "interest": float,
    "premium": float,
    "qx": _parse_qx,
    "t": int,
}


def _parse_row(row: dict[str, str | None], line: int) -> PolicyRecord:
    policy_id = (row["policy_id"] or "").strip()
    if not policy_id:
        raise ValueError(f"line {line}: policy_id is empty")
    values = {}
    for column, parse in _PARSERS.items():
        text = (row[column] or "").strip()
        if not text:
            raise ValueError(f"line {line}: {column} is empty")
        try:
            values[column] = parse(text)
        except ValueError:
            raise ValueError(f"line {line}: {column} cannot be parsed: {text!r}") from None
    return PolicyRecord(policy_id=policy_id, **values)


def read_policies(path: str | Path) -> list[PolicyRecord]:
    """Return the policies in file order, or raise ``ValueError`` if the file is invalid."""
    records: list[PolicyRecord] = []
    seen: set[str] = set()
    # utf-8-sig also accepts the byte order mark that spreadsheet exports add.
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        try:
            header = reader.fieldnames or []
            missing = [name for name in PolicyRecord._fields if name not in header]
            if missing:
                raise ValueError(f"missing required column: {', '.join(missing)}")
            for row in reader:
                record = _parse_row(row, reader.line_num)
                if record.policy_id in seen:
                    raise ValueError(
                        f"line {reader.line_num}: duplicate policy_id {record.policy_id!r}"
                    )
                seen.add(record.policy_id)
                records.append(record)
        except csv.Error as error:
            raise ValueError(f"line {reader.line_num}: {error}") from error
    if not records:
        raise ValueError("file has no data rows")
    return records


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m policy_reserve.cli", description="Read and check a CSV file of policies."
    )
    parser.add_argument("path", help="CSV file with one policy per row")
    args = parser.parse_args(argv)
    try:
        records = read_policies(args.path)
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(f"read {len(records)} policies")
    return 0


if __name__ == "__main__":
    sys.exit(main())
