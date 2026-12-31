"""Local CSV quality checks. Report counts, not cell values."""
from __future__ import annotations

import argparse
import csv
from datetime import date
import json
from pathlib import Path
import re
from typing import TextIO

VALID_FIELD_TYPES = ("integer", "decimal", "date")
_INTEGER_RE = re.compile(r"[+-]?[0-9]+")
_DECIMAL_RE = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)")
_ISO_DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


def _is_valid_value(value: str, field_type: str) -> bool:
    if field_type == "integer":
        return _INTEGER_RE.fullmatch(value) is not None
    if field_type == "decimal":
        return _DECIMAL_RE.fullmatch(value) is not None
    if field_type == "date":
        if _ISO_DATE_RE.fullmatch(value) is None:
            return False
        try:
            date.fromisoformat(value)
        except ValueError:
            return False
        return True
    raise ValueError("unsupported field type; expected integer, decimal, or date")


def parse_field_types(specs: list[str]) -> dict[str, str]:
    parsed: dict[str, str] = {}
    for spec in specs:
        if "=" not in spec:
            raise ValueError("invalid --type specification; expected COLUMN=TYPE")
        column, field_type = spec.rsplit("=", 1)
        if not column.strip():
            raise ValueError("empty column name in --type")
        if field_type not in VALID_FIELD_TYPES:
            raise ValueError(
                "unsupported field type; expected integer, decimal, or date"
            )
        if column in parsed:
            raise ValueError("duplicate typed-column arguments")
        parsed[column] = field_type
    return parsed


def inspect_csv(
    stream: TextIO,
    required: list[str],
    id_column: str | None,
    column_types: dict[str, str] | None = None,
) -> dict:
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
    typed = dict(column_types) if column_types else {}
    for col, field_type in typed.items():
        if not col or not col.strip():
            raise ValueError("empty typed column name")
        if field_type not in VALID_FIELD_TYPES:
            raise ValueError(
                "unsupported field type; expected integer, decimal, or date"
            )
        if col not in header:
            raise ValueError("typed column not found")

    positions = [header.index(col) for col in required]
    id_pos = header.index(id_column) if id_column is not None else None
    typed_positions = [
        (col, header.index(col), field_type) for col, field_type in typed.items()
    ]
    invalid_type_counts = {col: 0 for col in typed}
    seen: set[str] = set()
    total = malformed = missing = duplicates = invalid_type_rows = 0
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
        row_has_type_error = False
        for col, pos, field_type in typed_positions:
            value = row[pos].strip()
            if value and not _is_valid_value(value, field_type):
                invalid_type_counts[col] += 1
                row_has_type_error = True
        if row_has_type_error:
            invalid_type_rows += 1
    errors = malformed + missing + duplicates + invalid_type_rows
    report: dict = {
        "status": "pass" if errors == 0 else "fail",
        "rows": total,
        "columns": len(header),
        "malformed_rows": malformed,
        "missing_required_rows": missing,
        "duplicate_id_rows": duplicates,
    }
    if typed:
        report["invalid_type_rows"] = invalid_type_rows
        report["invalid_type_counts"] = invalid_type_counts
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path)
    parser.add_argument("--required", action="append", default=[], metavar="COLUMN")
    parser.add_argument("--id-column")
    parser.add_argument(
        "--type",
        dest="types",
        action="append",
        default=[],
        metavar="COLUMN=TYPE",
        help="Validate nonempty values in COLUMN as integer, decimal, or date (YYYY-MM-DD).",
    )
    args = parser.parse_args(argv)
    try:
        column_types = parse_field_types(args.types)
        with args.csv_file.open(encoding="utf-8-sig", newline="") as stream:
            report = inspect_csv(stream, args.required, args.id_column, column_types)
    except (OSError, UnicodeError, csv.Error):
        report = {"status": "invalid", "error": "unreadable or invalid CSV"}
    except ValueError as exc:
        report = {"status": "invalid", "error": str(exc)}
    print(json.dumps(report, sort_keys=True))
    return {"pass": 0, "fail": 1, "invalid": 2}[report["status"]]


if __name__ == "__main__":
    raise SystemExit(main())
