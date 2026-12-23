import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from session_summary import format_summary, stroke_count  # noqa: E402


class SessionSummaryTests(unittest.TestCase):
    def test_stroke_count_excludes_erasers(self):
        actions = [("stroke", []), ("erase", []), ("stroke", [])]
        self.assertEqual(stroke_count(actions), 2)

    def test_format_summary(self):
        self.assertEqual(
            format_summary([("stroke", [])], True, "dark"),
            "Strokes: 1  REC: on  Background: dark",
        )

    def test_empty_session_is_explicit(self):
        self.assertEqual(
            format_summary([], False, "camera"),
            "Strokes: 0  REC: off  Background: camera",
        )


if __name__ == "__main__":
    unittest.main()
