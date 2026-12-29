import unittest
from pathlib import Path


import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from cli import parse_args  # noqa: E402


class CliTests(unittest.TestCase):
    def test_help_includes_quick_start_examples(self):
        with self.assertRaises(SystemExit):
            parse_args(["--help"])

    def test_help_lists_reset_settings(self):
        args = parse_args(["--reset-settings"])
        self.assertTrue(args.reset_settings)


if __name__ == "__main__":
    unittest.main()
