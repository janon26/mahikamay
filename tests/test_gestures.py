import sys
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from gestures import (  # noqa: E402
    eraser_pose,
    finger_fully_extended,
    finger_up,
    fingers_down,
    fist_pose,
    index_fully_extended,
    index_only_pose,
    l_pose,
    open_palm_pose,
    pinky_only_pose,
    pinch_ratio,
    pinch_size,
    valid_pinch_bounds,
    thumb_extended,
)
from hand_assignment import assign_hands  # noqa: E402


def hand():
    """Create neutral landmarks with a palm ten units high."""
    points = [(0, 0)] * 21
    points[9] = (0, 10)
    return points


def set_finger(points, tip, pip, *, extended):
    points[tip - 2] = (0, -2 if extended else 0)
    points[tip] = (0, -10 if extended else 0)


class GestureTests(unittest.TestCase):
    def test_hand_assignment_uses_screen_side_for_new_hands(self):
        hands = assign_hands([
            {"label": "", "points": [(100, 20)]},
            {"label": "", "points": [(500, 20)]},
        ], 640)

        self.assertEqual(hands["Right"][0], (100, 20))
        self.assertEqual(hands["Left"][0], (500, 20))

    def test_hand_assignment_keeps_roles_when_hands_cross(self):
        first = assign_hands([
            {"label": "", "points": [(180, 20)]},
            {"label": "", "points": [(460, 20)]},
        ], 640)
        crossed = assign_hands([
            {"label": "", "points": [(430, 20)]},
            {"label": "", "points": [(210, 20)]},
        ], 640, {role: points[0] for role, points in first.items()})

        self.assertEqual(crossed["Right"][0], (210, 20))
        self.assertEqual(crossed["Left"][0], (430, 20))

    def test_hand_assignment_falls_back_after_a_hand_leaves(self):
        hands = assign_hands(
            [{"label": "", "points": [(500, 20)]}],
            640,
            {"Right": (180, 20), "Left": (460, 20)},
        )

        self.assertEqual(hands["Left"][0], (500, 20))

    def test_hand_assignment_reassigns_a_reentering_hand_by_side(self):
        previous = {"Right": (180, 20), "Left": (460, 20)}
        absent = assign_hands([], 640, previous)
        reentered = assign_hands(
            [{"label": "", "points": [(120, 20)]}, {"label": "", "points": [(520, 20)]}],
            640,
            absent,
        )

        self.assertEqual(reentered["Right"][0], (120, 20))
        self.assertEqual(reentered["Left"][0], (520, 20))

    def test_finger_up_and_extension(self):
        points = hand()
        points[5] = (0, 0)
        set_finger(points, 8, 6, extended=True)

        self.assertTrue(finger_up(points, 8))
        self.assertTrue(finger_fully_extended(points, 8, 5))

        set_finger(points, 8, 6, extended=False)
        self.assertFalse(finger_up(points, 8))

    def test_index_only_pose(self):
        points = hand()
        points[5] = (0, 0)
        set_finger(points, 8, 6, extended=True)

        self.assertTrue(index_only_pose(points))
        set_finger(points, 12, 10, extended=True)
        self.assertFalse(index_only_pose(points))

    def test_eraser_requires_close_index_and_middle(self):
        points = hand()
        points[5] = (0, 0)
        points[11] = (2, 0)
        set_finger(points, 8, 6, extended=True)
        set_finger(points, 12, 10, extended=True)

        self.assertTrue(eraser_pose(points))
        points[12] = (10, -10)
        self.assertFalse(eraser_pose(points))

    def test_fingers_down_and_pinch_ratio(self):
        points = hand()
        points[4] = (3, 0)
        points[8] = (4, 0)

        self.assertTrue(fingers_down(points))
        self.assertAlmostEqual(pinch_ratio(points), 0.1)
        set_finger(points, 12, 10, extended=True)
        self.assertFalse(fingers_down(points))

    def test_pinky_only_allows_no_other_extended_fingers(self):
        points = hand()
        points[17] = (0, 0)
        set_finger(points, 20, 18, extended=True)

        self.assertTrue(pinky_only_pose(points))
        set_finger(points, 8, 6, extended=True)
        self.assertFalse(pinky_only_pose(points))

    def test_l_pose_requires_index_and_thumb_only(self):
        points = hand()
        points[5] = (0, 0)
        points[4] = (10, 0)
        points[2] = (2, 0)
        set_finger(points, 8, 6, extended=True)

        self.assertTrue(l_pose(points))
        self.assertTrue(thumb_extended(points))
        points[4] = (2, 0)
        self.assertFalse(l_pose(points))
        self.assertFalse(thumb_extended(points))

    def test_normal_index_drawing_pose_is_not_an_l(self):
        points = hand()
        points[5] = (0, 0)
        points[2] = (2, 0)
        points[4] = (3, 0)
        set_finger(points, 8, 6, extended=True)

        self.assertTrue(index_only_pose(points))
        self.assertFalse(thumb_extended(points))
        self.assertFalse(l_pose(points))

    def test_fist_and_open_palm_are_opposites(self):
        points = hand()
        self.assertTrue(fist_pose(points))
        self.assertFalse(open_palm_pose(points))

        for tip, pip in ((8, 6), (12, 10), (16, 14), (20, 18)):
            set_finger(points, tip, pip, extended=True)
        self.assertFalse(fist_pose(points))
        self.assertTrue(open_palm_pose(points))

    def test_empty_hand_is_safe(self):
        self.assertFalse(finger_up([], 8))
        self.assertFalse(index_only_pose([]))
        self.assertFalse(eraser_pose([]))
        self.assertIsNone(pinch_ratio([]))

    def test_pinch_calibration_requires_a_useful_range(self):
        self.assertFalse(valid_pinch_bounds(None, 0.8, 0.2))
        self.assertFalse(valid_pinch_bounds(0.4, 0.5, 0.2))
        self.assertTrue(valid_pinch_bounds(0.2, 0.8, 0.2))

    def test_calibrated_pinch_maps_to_stable_size_limits(self):
        self.assertEqual(pinch_size(0.1, 0.2, 0.8, 8, 40), 8)
        self.assertEqual(pinch_size(0.9, 0.2, 0.8, 8, 40), 40)
        self.assertAlmostEqual(pinch_size(0.5, 0.2, 0.8, 8, 40), 24)

    def test_invalid_pinch_range_uses_minimum_size(self):
        self.assertEqual(pinch_size(0.5, 0.8, 0.2, 8, 40), 8)
        self.assertEqual(pinch_size(None, 0.2, 0.8, 8, 40), 8)


if __name__ == "__main__":
    unittest.main()
