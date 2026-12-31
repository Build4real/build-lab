import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("quality", ROOT / "quality.py")
quality = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(quality)


class QualityTests(unittest.TestCase):
    def test_valid(self):
        result = quality.inspect_csv(io.StringIO("id,item\n1,A\n2,B\n"), ["item"], "id")
        self.assertEqual(result, {"status": "pass", "rows": 2, "columns": 2,
                                 "malformed_rows": 0, "missing_required_rows": 0,
                                 "duplicate_id_rows": 0})

    def test_missing_malformed_duplicate(self):
        result = quality.inspect_csv(io.StringIO("id,item\nA,Name\n A, \nB,b,extra\n,Name\n"),
                                     ["item"], "id")
        self.assertEqual(result["status"], "fail")
        self.assertEqual(result["rows"], 4)
        self.assertEqual(result["malformed_rows"], 1)
        self.assertEqual(result["missing_required_rows"], 2)
        self.assertEqual(result["duplicate_id_rows"], 1)

    def test_invalid_header(self):
        for source in ("", "id,id\n", "id, \n"):
            with self.subTest(source=source), self.assertRaises(ValueError):
                quality.inspect_csv(io.StringIO(source), [], None)

    def test_unknown_column(self):
        with self.assertRaises(ValueError):
            quality.inspect_csv(io.StringIO("id\n"), ["unknown"], None)

    def test_no_data_rows(self):
        self.assertEqual(quality.inspect_csv(io.StringIO("id\n"), [], "id")["status"], "pass")

    def test_quoted_multiline(self):
        result = quality.inspect_csv(io.StringIO('id,item\n1,"line\nline"\n'), ["item"], "id")
        self.assertEqual(result["rows"], 1)

    def test_cli_uses_exit_codes_and_preserves_input(self):
        bad = ROOT / "fixtures" / "bad.csv"
        original = bad.read_bytes()
        result = subprocess.run([sys.executable, str(ROOT / "quality.py"), str(bad),
                                 "--required", "item", "--id-column", "id"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("Notebook", result.stdout)
        self.assertEqual(json.loads(result.stdout)["rows"], 3)
        self.assertEqual(bad.read_bytes(), original)

    def test_cli_invalid_csv_and_invalid_encoding(self):
        with tempfile.TemporaryDirectory() as directory:
            for contents in (b'id,item\n1,"incomplete', b'id,item\n\xff'):
                path = Path(directory) / "input.csv"
                path.write_bytes(contents)
                result = subprocess.run([sys.executable, str(ROOT / "quality.py"), str(path)],
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(json.loads(result.stdout)["status"], "invalid")

    def test_typed_validation_valid_and_blank_values(self):
        source = (
            "id,qty,price,recorded_on\n"
            "1, 0 , 12.50 , 2024-02-29 \n"
            "2,-7,+0.25,2026-01-01\n"
            "3,+42,.5,2026-12-31\n"
            "4,,   ,\n"
        )
        result = quality.inspect_csv(
            io.StringIO(source),
            [],
            "id",
            {"qty": "integer", "price": "decimal", "recorded_on": "date"},
        )
        self.assertEqual(
            result,
            {
                "status": "pass",
                "rows": 4,
                "columns": 4,
                "malformed_rows": 0,
                "missing_required_rows": 0,
                "duplicate_id_rows": 0,
                "invalid_type_rows": 0,
                "invalid_type_counts": {"qty": 0, "price": 0, "recorded_on": 0},
            },
        )

    def test_typed_validation_rejects_invalid_values(self):
        cases = {
            "integer": [
                "3.14",
                "3.0",
                "1_000",
                '"1,000"',
                "1e3",
                "abc",
                "٢",
                '"42\n1"',
            ],
            "decimal": [
                "NaN",
                "Infinity",
                "-inf",
                "1_000.5",
                '"1,000.50"',
                "$12.50",
                "1e5",
                "5.",
                ".",
                "12.3.4",
                "١٢.٣",
                '"12.5\n1"',
            ],
            "date": [
                "2025-02-29",
                "2026-13-01",
                "2026-00-10",
                "2026-04-31",
                "2026-1-5",
                "20260115",
                "2026-01-15T10:30:00",
                "15/01/2026",
                "0000-01-01",
                '"2026-01-15\n1"',
            ],
        }
        for field_type, bad_values in cases.items():
            for raw_value in bad_values:
                with self.subTest(field_type=field_type, value=raw_value):
                    csv_text = f"id,val\n1,{raw_value}\n"
                    result = quality.inspect_csv(
                        io.StringIO(csv_text), [], "id", {"val": field_type}
                    )
                    self.assertEqual(result["status"], "fail")
                    self.assertEqual(result["malformed_rows"], 0)
                    self.assertEqual(result["invalid_type_rows"], 1)
                    self.assertEqual(result["invalid_type_counts"], {"val": 1})
        self.assertFalse(quality._is_valid_value("42\n", "integer"))
        self.assertFalse(quality._is_valid_value("12.5\n", "decimal"))
        self.assertFalse(quality._is_valid_value("2026-01-15\n", "date"))

    def test_typed_validation_skips_malformed_and_counts_combined_errors(self):
        source = (
            "id,item,qty,price,recorded_on\n"
            "1,Notebook,bad_qty,bad_price,2026-02-30\n"
            "2,,nope,1.00,2026-01-15\n"
            "3,Pen,bad_qty,1.00,2026-01-15,extra\n"
        )
        result = quality.inspect_csv(
            io.StringIO(source),
            ["item"],
            "id",
            {"qty": "integer", "price": "decimal", "recorded_on": "date"},
        )
        self.assertEqual(result["status"], "fail")
        self.assertEqual(result["rows"], 3)
        self.assertEqual(result["malformed_rows"], 1)
        self.assertEqual(result["missing_required_rows"], 1)
        self.assertEqual(result["duplicate_id_rows"], 0)
        self.assertEqual(result["invalid_type_rows"], 2)
        self.assertEqual(
            result["invalid_type_counts"],
            {"qty": 2, "price": 1, "recorded_on": 1},
        )

    def test_parse_field_types_supports_equals_in_column_name(self):
        self.assertEqual(
            quality.parse_field_types(["a=b=integer", "cost=decimal"]),
            {"a=b": "integer", "cost": "decimal"},
        )

    def test_invalid_typed_configuration_raises(self):
        for spec in ("qty", "=integer", "  =integer", "qty=", "qty=float", "qty=int"):
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                quality.parse_field_types([spec])
        with self.assertRaises(ValueError):
            quality.parse_field_types(["qty=integer", "qty=decimal"])
        with self.assertRaises(ValueError):
            quality.inspect_csv(io.StringIO("id,qty\n1,2\n"), [], "id", {"missing": "integer"})
        with self.assertRaises(ValueError):
            quality.inspect_csv(io.StringIO("id,qty\n1,2\n"), [], "id", {"qty": "float"})
        with self.assertRaises(ValueError):
            quality.inspect_csv(io.StringIO("id,qty\n1,2\n"), [], "id", {" ": "integer"})

    def test_cli_typed_fixtures_exit_codes_and_no_value_leaks(self):
        typed_good = ROOT / "fixtures" / "typed_good.csv"
        good_run = subprocess.run(
            [
                sys.executable,
                str(ROOT / "quality.py"),
                str(typed_good),
                "--required",
                "item",
                "--id-column",
                "id",
                "--type",
                "qty=integer",
                "--type",
                "price=decimal",
                "--type",
                "recorded_on=date",
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(good_run.returncode, 0)
        good_report = json.loads(good_run.stdout)
        self.assertEqual(good_report["status"], "pass")
        self.assertEqual(good_report["invalid_type_rows"], 0)
        self.assertEqual(
            good_report["invalid_type_counts"],
            {"qty": 0, "price": 0, "recorded_on": 0},
        )

        typed_bad = ROOT / "fixtures" / "typed_bad.csv"
        original = typed_bad.read_bytes()
        bad_run = subprocess.run(
            [
                sys.executable,
                str(ROOT / "quality.py"),
                str(typed_bad),
                "--required",
                "item",
                "--id-column",
                "id",
                "--type",
                "qty=integer",
                "--type",
                "price=decimal",
                "--type",
                "recorded_on=date",
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(bad_run.returncode, 1)
        for secret_cell in ("three", "NaN", "2026-02-30", "2026-13-01", "Notebook", "4.5"):
            self.assertNotIn(secret_cell, bad_run.stdout)
        bad_report = json.loads(bad_run.stdout)
        self.assertEqual(bad_report["status"], "fail")
        self.assertEqual(bad_report["rows"], 4)
        self.assertEqual(bad_report["invalid_type_rows"], 3)
        self.assertEqual(
            bad_report["invalid_type_counts"],
            {"qty": 2, "price": 1, "recorded_on": 2},
        )
        self.assertEqual(typed_bad.read_bytes(), original)

    def test_cli_invalid_type_config_exits_2(self):
        good = ROOT / "fixtures" / "good.csv"
        for extra_args in (
            ["--type", "item"],
            ["--type", "item=unknown"],
            ["--type", "missing=integer"],
            ["--type", "item=integer", "--type", "item=decimal"],
        ):
            with self.subTest(extra_args=extra_args):
                result = subprocess.run(
                    [sys.executable, str(ROOT / "quality.py"), str(good), *extra_args],
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(result.returncode, 2)
                self.assertEqual(json.loads(result.stdout)["status"], "invalid")
                self.assertNotIn("Notebook", result.stdout)


if __name__ == "__main__":
    unittest.main()
