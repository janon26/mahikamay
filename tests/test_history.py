import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from history import append_action  # noqa: E402


class HistoryTests(unittest.TestCase):
    def test_append_keeps_newest_actions(self):
        actions = []
        for number in range(4):
            append_action(actions, number, 2)

        self.assertEqual(actions, [2, 3])

    def test_append_preserves_history_under_limit(self):
        actions = ["first"]
        append_action(actions, "second", 3)

        self.assertEqual(actions, ["first", "second"])

    def test_nonpositive_limit_clears_history(self):
        actions = ["old"]
        append_action(actions, "new", 0)

        self.assertEqual(actions, [])


if __name__ == "__main__":
    unittest.main()
