"""User-tunable values for MahiKamay."""

from pathlib import Path


WINDOW = "🪄 MahiKamay"
CAMERA_SIZE = (1280, 720)
CAMERA_INDEX = 0
CAMERA_RETRY_DELAY_SECS = 0.2

# BGR: red, orange, yellow, green, blue, violet.
COLORS = [
    (0, 0, 255), (0, 128, 255), (0, 255, 255),
    (0, 200, 0), (255, 0, 0), (211, 0, 148),
]

# Sizes are logical pixels for a 640-wide frame; the app scales them to the camera.
ERASE_RADIUS = 25
MIN_ERASER, MAX_ERASER = 8, 80
ERASER_STEP = 2
MIN_BRUSH, MAX_BRUSH = 2, 40
TOGETHER = 0.3
TOGGLE_SECS, CLEAR_SECS = 0.7, 1.0
FPS_WINDOW_SECS, MIN_FPS = 1.0, 25
FPS_SAMPLE_LIMIT = 120
SMOOTHING_POINTS = 5
MAX_HISTORY_ACTIONS = 500
BRUSH_CONFIRM_SECS = 0.5
BRUSH_SMOOTHING = 0.2
BRUSH_STABLE_TOLERANCE = 2.0
RESIZE_LOSS_GRACE_SECS = 0.2
PINCH_DEFAULT_MIN, PINCH_DEFAULT_MAX = 0.15, 1.0
PINCH_MIN_SPAN = 0.2
CALIBRATION_SECS = 5.0
SHAPE_HOLD_SECS = 1.0
SHAPE_MIN_POINTS = 12
SHAPE_MIN_SIZE = 30
TUTORIAL_SECS = 10.0
TOGGLE_FLASH_SECS = 0.35
GLOW_RADIUS = 18
GLOW_ALPHA = 0.45
RAINBOW_STEP = 3
BACKGROUND_MODES = ("camera", "dark", "whiteboard")
RECORDING_FPS = 30
RECORDING_CODEC = "mp4v"
DRAWINGS_DIR = Path(__file__).resolve().parent.parent / "drawings"
RECORDINGS_DIR = Path(__file__).resolve().parent.parent / "recordings"

SETTINGS_FILE = Path(__file__).resolve().parent.parent / "settings.json"
