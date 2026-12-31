# Local CSV quality CLI

Dependency-free Python 3.10+. No accounts, paid API, or network requests. The report contains counts only and does not print values or alter the file.

From the root of this repository:

```sh
python reference/csv-quality/quality.py reference/csv-quality/fixtures/good.csv --required item --id-column id
python reference/csv-quality/quality.py reference/csv-quality/fixtures/bad.csv --required item --id-column id
python -m unittest discover -s reference/csv-quality/tests -v
```

Exit code **0** means checks passed, **1** means quality problems, **2** means an unreadable file, invalid CSV, or invalid selected columns. Row-width failures are counted separately and not evaluated for missing values or duplicates. IDs are case-sensitive after trimming outer whitespace; each repeated non-empty ID after the first counts once. A missing or whitespace-only row ID counts as missing even if not listed separately as a required field. Blank rows count as malformed when width differs; an empty data section with a valid header passes. The validator is not a general schema validator and does not verify type, semantic, or domain constraints. It keeps unique IDs in memory; choose smaller test files when memory is limited.

All fixtures contain invented values. Real confidential CSVs should never be attached to issues or PRs.
