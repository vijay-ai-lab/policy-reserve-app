"""Read and check a CSV file of synthetic policies.

Usage: ``python -m policy_reserve.cli policies.csv``
"""

from __future__ import annotations

import csv
import sys
from collections.abc import Callable, Sequence
from os import PathLike
from typing import Any


def _parse_qx(text: str) -> list[float]:
    return [float(q) for q in text.split(";")]


_PARSERS: dict[str, Callable[[str], Any]] = {
    "face": float,
    "interest": float,
    "premium": float,
    "qx": _parse_qx,
    "t": int,
}
_COLUMNS = ("policy_id", *_PARSERS)


def read_policies(path: str | PathLike[str]) -> list[dict[str, Any]]:
    """Return one record per data row, in file order.

    Raises ValueError if the content is invalid and OSError if the file cannot be read.
    Values are parsed but not range checked.
    """
    records: list[dict[str, Any]] = []
    seen: set[str] = set()
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        try:
            missing = [name for name in _COLUMNS if name not in (reader.fieldnames or ())]
            if missing:
                raise ValueError(f"missing column: {', '.join(missing)}")
            for row in reader:
                record = _parse_row(row, reader.line_num)
                if record["policy_id"] in seen:
                    raise ValueError(
                        f"line {reader.line_num}: repeated policy_id {record['policy_id']!r}"
                    )
                seen.add(record["policy_id"])
                records.append(record)
        except csv.Error as exc:
            raise ValueError(f"line {reader.line_num}: {exc}") from exc
    if not records:
        raise ValueError("file has no data rows")
    return records


def _parse_row(row: dict[str, str | None], line: int) -> dict[str, Any]:
    # A short row gives None for the columns it lacks, so treat None as empty.
    policy_id = (row["policy_id"] or "").strip()
    if not policy_id:
        raise ValueError(f"line {line}: policy_id is empty")
    record: dict[str, Any] = {"policy_id": policy_id}
    for column, parse in _PARSERS.items():
        text = (row[column] or "").strip()
        if not text:
            raise ValueError(f"line {line}: {column} is empty")
        try:
            record[column] = parse(text)
        except ValueError:
            raise ValueError(f"line {line}: {column} cannot be parsed: {text!r}") from None
    return record


def main(argv: Sequence[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print("error: expected one argument, the path of a CSV file", file=sys.stderr)
        return 1
    try:
        policies = read_policies(args[0])
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"read {len(policies)} policies")
    return 0


if __name__ == "__main__":
    sys.exit(main())
