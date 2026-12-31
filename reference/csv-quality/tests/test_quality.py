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


if __name__ == "__main__":
    unittest.main()
