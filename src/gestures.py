"""Pure hand-pose checks used by the drawing application.

Each function accepts MediaPipe-style landmark points and returns a boolean or
a measured value. No camera, clock, canvas, or application state is accessed.
"""

import math

from config import TOGETHER


def finger_up(hand, tip):
    """Return whether a fingertip is above its middle joint."""
    return bool(hand) and hand[tip][1] < hand[tip - 2][1]


def finger_fully_extended(hand, tip, mcp, extension_ratio=2.2):
    """Return whether a finger is up and clearly extended."""
    return (
        finger_up(hand, tip)
        and math.dist(hand[mcp], hand[tip])
        > extension_ratio * max(math.dist(hand[mcp], hand[tip - 2]), 1)
    )


def index_fully_extended(hand):
    """Return whether both index joints are straight."""
    return finger_fully_extended(hand, 8, 5)


def thumb_extended(hand):
    """Return whether the thumb is clearly extended from its base joint."""
    return bool(hand) and math.dist(hand[4], hand[0]) > 1.6 * max(math.dist(hand[2], hand[0]), 1)


def l_pose(hand):
    """Return whether only the index and thumb form a separated L."""
    if not hand or not index_fully_extended(hand) or any(finger_up(hand, tip) for tip in (12, 16, 20)):
        return False
    palm = max(math.dist(hand[0], hand[9]), 1)
    return thumb_extended(hand) and math.dist(hand[4], hand[8]) > 0.65 * palm


def index_only_pose(hand):
    """Return whether only the index finger is up."""
    return bool(hand) and finger_up(hand, 8) and not any(
        finger_up(hand, tip) for tip in (12, 16, 20)
    )


def eraser_pose(hand):
    """Return whether index and middle fingers are up and close together."""
    if not hand or not finger_up(hand, 8) or not finger_up(hand, 12):
        return False
    if finger_up(hand, 16) or finger_up(hand, 20):
        return False
    return math.dist(hand[8], hand[12]) < TOGETHER * math.dist(hand[0], hand[9])


def fingers_down(hand, tips=(12, 16, 20)):
    """Return whether the specified fingers are all folded."""
    return bool(hand) and all(not finger_up(hand, tip) for tip in tips)


def pinch_ratio(hand):
    """Return thumb-index distance normalized by palm size, or None."""
    if not hand:
        return None
    return math.dist(hand[4], hand[8]) / max(math.dist(hand[0], hand[9]), 1)


def valid_pinch_bounds(low, high, minimum_span):
    """Return whether a captured pinch range is wide enough to use."""
    return low is not None and high is not None and high - low >= minimum_span


def pinch_size(ratio, low, high, minimum, maximum):
    """Map a calibrated pinch ratio to a bounded brush or eraser size."""
    if ratio is None or high <= low:
        return minimum
    ratio = min(max(ratio, low), high)
    return minimum + (maximum - minimum) * (ratio - low) / (high - low)


def pinky_only_pose(hand):
    """Return whether only a slightly bent pinky is extended."""
    return bool(hand) and finger_fully_extended(hand, 20, 17, 1.7) and not any(
        finger_up(hand, tip) for tip in (8, 12, 16)
    )


def fist_pose(hand):
    """Return whether all four fingers are folded."""
    return bool(hand) and not any(finger_up(hand, tip) for tip in (8, 12, 16, 20))


def open_palm_pose(hand):
    """Return whether all four fingers are up."""
    return bool(hand) and all(finger_up(hand, tip) for tip in (8, 12, 16, 20))
