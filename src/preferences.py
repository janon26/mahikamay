import json
import math

from config import (
    COLORS, MAX_BRUSH, MIN_BRUSH, PINCH_DEFAULT_MAX, PINCH_DEFAULT_MIN,
    PINCH_MIN_SPAN, SETTINGS_FILE,
)


def load_settings(path=SETTINGS_FILE):
    defaults = {
        "brush_size": 8.0, "color_index": 5, "tutorial_seen": False,
        "pinch_min": PINCH_DEFAULT_MIN, "pinch_max": PINCH_DEFAULT_MAX,
    }
    try:
        with path.open(encoding="utf-8") as file:
            saved = json.load(file)
        if not isinstance(saved, dict):
            raise ValueError("settings must be an object")
        pinch_min = float(saved.get("pinch_min", defaults["pinch_min"]))
        pinch_max = float(saved.get("pinch_max", defaults["pinch_max"]))
        finite = all(math.isfinite(value) for value in (pinch_min, pinch_max))
        if not finite or pinch_max - pinch_min < PINCH_MIN_SPAN:
            pinch_min, pinch_max = defaults["pinch_min"], defaults["pinch_max"]
        brush_size = float(saved.get("brush_size", 8))
        if not math.isfinite(brush_size):
            brush_size = defaults["brush_size"]
        return {
            "brush_size": min(max(brush_size, MIN_BRUSH), MAX_BRUSH),
            "color_index": min(max(int(saved.get("color_index", 5)), 0), len(COLORS) - 1),
            "tutorial_seen": bool(saved.get("tutorial_seen", False)),
            "pinch_min": pinch_min, "pinch_max": pinch_max,
        }
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        return defaults


def save_settings(brush_size, color_index, tutorial_seen=True,
                  pinch_min=PINCH_DEFAULT_MIN, pinch_max=PINCH_DEFAULT_MAX,
                  path=SETTINGS_FILE):
    data = {
        "brush_size": round(brush_size, 2), "color_index": color_index,
        "tutorial_seen": tutorial_seen, "pinch_min": round(pinch_min, 4),
        "pinch_max": round(pinch_max, 4),
    }
    temporary = path.with_suffix(path.suffix + ".tmp")
    try:
        with temporary.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)
            file.write("\n")
        temporary.replace(path)
    except OSError:
        temporary.unlink(missing_ok=True)


def reset_settings(path=SETTINGS_FILE):
    """Restore the first-run preferences at the requested path."""
    save_settings(8.0, 5, False, PINCH_DEFAULT_MIN, PINCH_DEFAULT_MAX, path)
