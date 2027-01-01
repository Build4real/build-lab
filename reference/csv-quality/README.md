# Local CSV quality CLI

Dependency-free Python 3.12+. CI checks Python 3.12 and 3.15; other projects may have different requirements. No accounts, paid API, or network requests. The report contains counts only and does not print values or alter the file.

From the root of this repository:

```sh
python reference/csv-quality/quality.py reference/csv-quality/fixtures/good.csv --required item --id-column id
python reference/csv-quality/quality.py reference/csv-quality/fixtures/bad.csv --required item --id-column id
python reference/csv-quality/quality.py reference/csv-quality/fixtures/typed_good.csv --required item --id-column id --type qty=integer --type price=decimal --type recorded_on=date
python reference/csv-quality/quality.py reference/csv-quality/fixtures/typed_bad.csv --required item --id-column id --type qty=integer --type price=decimal --type recorded_on=date
python -m unittest discover -s reference/csv-quality/tests -v
```

Exit code **0** means checks passed, **1** means quality problems, **2** means an unreadable file, invalid CSV, or invalid configuration (such as invalid selected columns or `--type` specs). Row-width failures are counted separately and not evaluated for missing values, duplicates, or field types. IDs are case-sensitive after trimming outer whitespace; each repeated non-empty ID after the first counts once. A missing or whitespace-only row ID counts as missing even if not listed separately as a required field. Blank rows count as malformed when width differs; an empty data section with a valid header passes.

Optional typed-field validation uses repeatable `--type COLUMN=TYPE` flags with `TYPE` set to:

- `integer`: optional `+`/`-` sign followed by ASCII digits (`0-9`); rejects decimals, underscores, commas, scientific notation, and Unicode digits.
- `decimal`: optional `+`/`-` sign and finite base-10 digits with an optional fractional part (e.g. `12`, `-0.5`, `.75`); rejects `NaN`, `Infinity`, underscores, commas, currency symbols, scientific notation, and trailing decimal points.
- `date`: strict ISO 8601 calendar date `YYYY-MM-DD` (e.g. `2024-02-29`); rejects invalid calendar dates, missing zero-padding, compact `YYYYMMDD`, and datetimes.

Outer whitespace is trimmed before type checking. Empty or whitespace-only cells are skipped by type checks (use `--required` or `--id-column` to reject blanks). When at least one `--type` flag is supplied, the JSON report adds `invalid_type_rows` (rows with one or more invalid nonempty typed cells) and `invalid_type_counts` (per-column invalid counts, never raw cell values). When no `--type` flags are supplied, the report schema is unchanged.

The validator is not a general schema validator and does not verify semantic or domain constraints beyond the rules above. It keeps unique IDs in memory; choose smaller test files when memory is limited.

All fixtures contain invented values. Real confidential CSVs should never be attached to issues or PRs.
