# CSV quality checker

**Difficulty:** Beginner · **Timebox:** 1–2 evenings · **Starter:** [reference project](../reference/csv-quality/README.md)

**Problem:** A team receives a spreadsheet export and needs consistent quality signals before further processing. Work with fictional inventory or events only.

**Deliver:** CLI returning JSON counts and safe exit codes; README; regression tests. Use Python 3.10+, standard-library csv, argparse and unittest.

**Acceptance tests:**
- Valid CSV returns zero and accurate row/column counts.
- Empty required values, malformed row width and repeated IDs are detected.
- Missing or duplicate header columns and unreadable/invalid UTF-8 inputs return invalid-input status.
- Output does not reveal cell values; input stays unmodified.
- A contributor can reproduce with one local test command and a synthetic CSV.

**Extensions:** Configure field types, compare schemas or add a local HTML report. Keep validation predictable; don't upload CSVs.
