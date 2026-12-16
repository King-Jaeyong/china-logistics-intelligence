import json
from pathlib import Path
import unittest

from briefing import aggregate, markdown


class BriefingTests(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads(Path("examples/observations.json").read_text(encoding="utf-8"))

    def test_week_excludes_following_monday(self):
        report = aggregate(self.rows, "weekly", "2026-01-05")
        self.assertEqual(report["metrics"][0]["median"], 105)
        self.assertIn("example.org", markdown(report))

    def test_month_includes_three_observations(self):
        report = aggregate(self.rows, "monthly", "2026-01")
        self.assertEqual(report["metrics"][0]["count"], 3)

    def test_rejects_duplicates(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            aggregate(self.rows + self.rows, "monthly", "2026-01")
