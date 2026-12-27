import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from rendering import (  # noqa: E402
    background_frame, draw_glow, draw_hold_progress, next_background, rainbow_color,
)


class RenderingTests(unittest.TestCase):
    def test_background_modes(self):
        camera = np.full((2, 3, 3), 40, dtype=np.uint8)
        self.assertTrue(np.array_equal(background_frame(camera, "camera"), camera))
        self.assertEqual(background_frame(camera, "dark").max(), 0)
        self.assertEqual(background_frame(camera, "whiteboard").min(), 255)
        self.assertTrue(np.array_equal(background_frame(camera, "unknown"), camera))
        self.assertEqual(camera.max(), 40)

    def test_background_modes_cycle(self):
        modes = ("camera", "dark", "whiteboard")
        self.assertEqual(next_background("camera", modes), "dark")
        self.assertEqual(next_background("whiteboard", modes), "camera")
        self.assertEqual(next_background("unknown", modes), "camera")
        self.assertEqual(next_background("camera", ()), "camera")

    def test_rainbow_wraps_and_changes_hue(self):
        self.assertEqual(rainbow_color(0), rainbow_color(180))
        self.assertNotEqual(rainbow_color(0), rainbow_color(60))

    def test_rainbow_sequence_changes_each_segment_colour(self):
        colors = [rainbow_color(hue) for hue in (0, 3, 6)]
        self.assertEqual(len(set(colors)), 3)

    def test_glow_changes_only_the_display_frame(self):
        frame = np.zeros((40, 40, 3), dtype=np.uint8)
        segments = [((20, 10), (20, 30), (0, 0, 255), 4)]
        draw_glow(frame, segments)

        self.assertGreater(frame[:, :, 2].max(), 0)
        self.assertEqual(frame[:, :, 1].max(), 0)
        self.assertEqual(segments[0][0:2], ((20, 10), (20, 30)))

    def test_empty_strokes_are_a_noop(self):
        frame = np.zeros((10, 10, 3), dtype=np.uint8)
        draw_glow(frame, [], (0, 0, 255))
        self.assertEqual(frame.max(), 0)

    def test_hold_progress_draws_only_a_clamped_arc(self):
        frame = np.zeros((80, 80, 3), dtype=np.uint8)
        draw_hold_progress(frame, (40, 40), 2)
        self.assertGreater(frame.max(), 0)
        frame[:] = 0
        draw_hold_progress(frame, (40, 40), 0)
        self.assertEqual(frame.max(), 0)


if __name__ == "__main__":
    unittest.main()
