import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from preferences import load_settings, reset_settings, save_settings  # noqa: E402


class PreferenceTests(unittest.TestCase):
    def test_round_trip_preserves_user_preferences(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "settings.json"
            save_settings(17.34, 2, True, 0.2, 0.9, path)
            self.assertEqual(load_settings(path), {
                "brush_size": 17.34, "color_index": 2, "tutorial_seen": True,
                "pinch_min": 0.2, "pinch_max": 0.9,
            })
            self.assertFalse(path.with_suffix(".json.tmp").exists())

    def test_corrupt_settings_fall_back_to_defaults(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "settings.json"
            path.write_text("not json", encoding="utf-8")
            self.assertFalse(load_settings(path)["tutorial_seen"])

    def test_non_object_settings_fall_back_to_defaults(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "settings.json"
            path.write_text("[]", encoding="utf-8")
            self.assertFalse(load_settings(path)["tutorial_seen"])

    def test_out_of_range_values_are_clamped(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "settings.json"
            path.write_text(json.dumps({"brush_size": 999, "color_index": -2}), encoding="utf-8")
            settings = load_settings(path)
            self.assertEqual(settings["brush_size"], 40)
            self.assertEqual(settings["color_index"], 0)

    def test_non_finite_numbers_use_safe_defaults(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "settings.json"
            path.write_text(json.dumps({"brush_size": float("nan"), "pinch_min": float("inf")}), encoding="utf-8")
            settings = load_settings(path)
            self.assertEqual(settings["brush_size"], 8.0)
            self.assertEqual((settings["pinch_min"], settings["pinch_max"]), (0.15, 1.0))

    def test_reset_restores_first_run_preferences(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "settings.json"
            save_settings(17, 2, True, 0.2, 0.9, path)
            reset_settings(path)
            self.assertEqual(load_settings(path), {
                "brush_size": 8.0, "color_index": 5, "tutorial_seen": False,
                "pinch_min": 0.15, "pinch_max": 1.0,
            })


if __name__ == "__main__":
    unittest.main()
