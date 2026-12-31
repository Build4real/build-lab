"""Local CSV quality checks. Report counts, not cell values."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import TextIO


def inspect_csv(stream: TextIO, required: list[str], id_column: str | None) -> dict:
    reader = csv.reader(stream, strict=True)
    header = next(reader, None)
    if not header or any(not col.strip() for col in header):
        raise ValueError("empty or missing header")
    if len(set(header)) != len(header):
        raise ValueError("duplicate column names")
    if len(set(required)) != len(required):
        raise ValueError("duplicate required-column arguments")
    if any(col not in header for col in required):
        raise ValueError("required column not found")
    if id_column is not None and id_column not in header:
        raise ValueError("ID column not found")

    positions = [header.index(col) for col in required]
    id_pos = header.index(id_column) if id_column is not None else None
    seen: set[str] = set()
    total = malformed = missing = duplicates = 0
    for row in reader:
        total += 1
        if len(row) != len(header):
            malformed += 1
            continue
        blanks = any(not row[pos].strip() for pos in positions)
        if id_pos is not None:
            key = row[id_pos].strip()
            blanks = blanks or not key
            if key:
                if key in seen:
                    duplicates += 1
                seen.add(key)
        if blanks:
            missing += 1
    errors = malformed + missing + duplicates
    return {
        "status": "pass" if errors == 0 else "fail",
        "rows": total,
        "columns": len(header),
        "malformed_rows": malformed,
        "missing_required_rows": missing,
        "duplicate_id_rows": duplicates,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path)
    parser.add_argument("--required", action="append", default=[], metavar="COLUMN")
    parser.add_argument("--id-column")
    args = parser.parse_args(argv)
    try:
        with args.csv_file.open(encoding="utf-8-sig", newline="") as stream:
            report = inspect_csv(stream, args.required, args.id_column)
    except (OSError, UnicodeError, csv.Error):
        report = {"status": "invalid", "error": "unreadable or invalid CSV"}
    except ValueError as exc:
        report = {"status": "invalid", "error": str(exc)}
    print(json.dumps(report, sort_keys=True))
    return {"pass": 0, "fail": 1, "invalid": 2}[report["status"]]


if __name__ == "__main__":
    raise SystemExit(main())
