"""Validate the small original skill pack without external dependencies."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


class SkillTests(unittest.TestCase):
    def test_skill_metadata_and_boundaries(self):
        skills = sorted(ROOT.glob("*/SKILL.md"))
        self.assertGreaterEqual(len(skills), 4)
        for path in skills:
            with self.subTest(skill=path.parent.name):
                text = path.read_text(encoding="utf-8")
                match = re.fullmatch(r"---\n(.+?)\n---\n(.+)", text, re.S)
                self.assertIsNotNone(match)
                meta, body = match.groups()
                fields = dict(line.split(": ", 1) for line in meta.splitlines())
                self.assertEqual(fields["name"], path.parent.name)
                self.assertRegex(fields["name"], r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
                self.assertLessEqual(len(fields["name"]), 64)
                self.assertTrue(1 <= len(fields["description"]) <= 1024)
                self.assertEqual(fields["license"], "MIT")
                self.assertLessEqual(len(fields["compatibility"]), 500)
                self.assertNotIn("allowed-tools", fields)
                self.assertRegex(body.lower(), r"authoriz|approval")
                self.assertGreater(len(body), 250)


if __name__ == "__main__":
    unittest.main()
