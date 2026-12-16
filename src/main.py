import argparse
import math
import json
import os
import sys
import time
from collections import deque
import cv2
import numpy as np

from config import (
    BRUSH_CONFIRM_SECS, BRUSH_SMOOTHING, BRUSH_STABLE_TOLERANCE,
    CALIBRATION_SECS, PINCH_DEFAULT_MAX, PINCH_DEFAULT_MIN, PINCH_MIN_SPAN,
    CAMERA_INDEX, CAMERA_SIZE, CLEAR_SECS, COLORS, ERASE_RADIUS,
    ERASER_STEP, MAX_BRUSH, MAX_ERASER, MIN_BRUSH, MIN_ERASER,
    RESIZE_LOSS_GRACE_SECS, SETTINGS_FILE, SHAPE_HOLD_SECS, SHAPE_MIN_POINTS, SHAPE_MIN_SIZE,
    SMOOTHING_POINTS, TOGGLE_SECS, FPS_WINDOW_SECS, FPS_SAMPLE_LIMIT, MIN_FPS, WINDOW,
    TUTORIAL_SECS, TOGGLE_FLASH_SECS,
    GLOW_RADIUS, GLOW_ALPHA, BACKGROUND_MODES,
    RAINBOW_STEP, RECORDING_FPS, RECORDINGS_DIR,
)
from gestures import (
    eraser_pose, fingers_down, fist_pose, index_fully_extended,
    index_only_pose, l_pose, open_palm_pose, pinky_only_pose, thumb_extended,
    pinch_ratio, pinch_size, valid_pinch_bounds,
)
from hand_tracker import HAND_LINES, HandTracker
from rendering import background_frame, draw_glow, next_background, rainbow_color
from recorder import SessionRecorder

since = {}  # when each gesture started being held


def hold(name, active, secs):
    """0..1 progress of holding a gesture; 1 means it has been held long enough."""
    if not active:
        since.pop(name, None)
        return 0
    return min((time.time() - since.setdefault(name, time.time())) / secs, 1)


scale = 1.0


def px(n):
    return max(round(n * scale), 1)


def mirror_point(point, enabled=None):
    enabled = mirror_mode if enabled is None else enabled
    return (width - 1 - point[0], point[1]) if enabled else point


def mirror_actions(actions):
    mirrored = []
    for action in actions:
        if action[0] == "stroke":
            segments = [
                (mirror_point(start, True), mirror_point(end, True), color, thickness)
                for start, end, color, thickness in action[1]
            ]
            mirrored.append(("stroke", segments))
        else:
            segments = [(mirror_point(center, True), radius) for center, radius in action[1]]
            mirrored.append(("erase", segments))
    return mirrored


def load_settings():
    """Load saved brush preferences, falling back to the defaults if needed."""
    defaults = {
        "brush_size": 8.0, "color_index": 5, "tutorial_seen": False,
        "pinch_min": PINCH_DEFAULT_MIN, "pinch_max": PINCH_DEFAULT_MAX,
    }
    try:
        with SETTINGS_FILE.open(encoding="utf-8") as file:
            saved = json.load(file)
        brush_size = float(saved.get("brush_size", defaults["brush_size"]))
        color_index = int(saved.get("color_index", defaults["color_index"]))
        tutorial_seen = bool(saved.get("tutorial_seen", defaults["tutorial_seen"]))
        pinch_min = float(saved.get("pinch_min", defaults["pinch_min"]))
        pinch_max = float(saved.get("pinch_max", defaults["pinch_max"]))
        if pinch_max - pinch_min < PINCH_MIN_SPAN:
            pinch_min, pinch_max = defaults["pinch_min"], defaults["pinch_max"]
        return {
            "brush_size": min(max(brush_size, MIN_BRUSH), MAX_BRUSH),
            "color_index": min(max(color_index, 0), len(COLORS) - 1),
            "tutorial_seen": tutorial_seen,
            "pinch_min": pinch_min,
            "pinch_max": pinch_max,
        }
    except (OSError, AttributeError, ValueError, TypeError, json.JSONDecodeError):
        return defaults


def save_settings(brush_size, color_index, tutorial_seen=True,
                  pinch_min=PINCH_DEFAULT_MIN, pinch_max=PINCH_DEFAULT_MAX):
    """Save preferences without putting machine-specific state into Git."""
    try:
        with SETTINGS_FILE.open("w", encoding="utf-8") as file:
            json.dump(
                {"brush_size": round(brush_size, 2), "color_index": color_index,
                 "tutorial_seen": tutorial_seen, "pinch_min": round(pinch_min, 4),
                 "pinch_max": round(pinch_max, 4)},
                file,
                indent=2,
            )
            file.write("\n")
    except OSError:
        # A read-only directory should not stop the drawing app from running.
        pass


def draw_brush_segment(canvas, start, end, color, thickness):
    """Draw a solid stroke with round caps, avoiding dark halos on transparency."""
    radius = max(thickness // 2, 1)
    cv2.line(canvas, start, end, color, thickness, cv2.LINE_8)
    cv2.circle(canvas, start, radius, color, cv2.FILLED, cv2.LINE_8)
    cv2.circle(canvas, end, radius, color, cv2.FILLED, cv2.LINE_8)


def redraw_canvas(canvas, actions):
    """Rebuild the canvas from ordered drawing and erasing actions."""
    canvas[:] = 0
    for action in actions:
        if action[0] == "stroke":
            for start, end, color, thickness in action[1]:
                draw_brush_segment(canvas, start, end, color, thickness)
        else:
            for center, radius in action[1]:
                cv2.circle(canvas, center, radius, 0, cv2.FILLED)


def add_action(action):
    strokes.append(action)
    redo_actions.clear()


def stroke_segments(points, color, thickness):
    """Convert a closed point path into the segment format used by undo."""
    return [
        (tuple(start), tuple(end), color, thickness)
        for start, end in zip(points, points[1:])
    ]


def shape_points(points):
    """Return clean points for a confident triangle, rectangle, or ellipse."""
    if len(points) < SHAPE_MIN_POINTS:
        return None
    contour = np.asarray(points, dtype=np.int32).reshape(-1, 1, 2)
    perimeter = cv2.arcLength(contour, True)
    area = abs(cv2.contourArea(contour))
    if perimeter < SHAPE_MIN_SIZE or area < SHAPE_MIN_SIZE ** 2:
        return None

    approximation = cv2.approxPolyDP(contour, 0.04 * perimeter, True).reshape(-1, 2)
    if len(approximation) == 3 and cv2.isContourConvex(approximation.reshape(-1, 1, 2)):
        return np.vstack((approximation, approximation[0]))

    # Rough rectangles often simplify to 5 or 6 corners. Validate their
    # minimum-area box before ellipse fitting, so they are not mistaken for circles.
    if 4 <= len(approximation) <= 6 and cv2.isContourConvex(approximation.reshape(-1, 1, 2)):
        (_, _), (width, height), _ = cv2.minAreaRect(contour)
        box_area = width * height
        box_perimeter = 2 * (width + height)
        if box_area and box_perimeter and area / box_area >= 0.55 and perimeter / box_perimeter >= 0.84:
            box = cv2.boxPoints(cv2.minAreaRect(contour)).astype(np.int32)
            return np.vstack((box, box[0]))

    if len(points) >= 5:
        ellipse = cv2.fitEllipse(contour)
        (cx, cy), (major, minor), angle = ellipse
        ellipse_area = math.pi * major * minor / 4
        if ellipse_area and area / ellipse_area >= 0.65:
            radians = math.radians(angle)
            cos_angle, sin_angle = math.cos(radians), math.sin(radians)
            result = []
            for step in range(65):
                theta = 2 * math.pi * step / 64
                x = (major / 2) * math.cos(theta)
                y = (minor / 2) * math.sin(theta)
                result.append((round(cx + x * cos_angle - y * sin_angle), round(cy + x * sin_angle + y * cos_angle)))
            return np.asarray(result, dtype=np.int32)
    return None


def save_drawing(canvas):
    """Save the ink as a transparent PNG, leaving the empty canvas transparent."""
    drawings_dir = SETTINGS_FILE.parent / "drawings"
    drawings_dir.mkdir(exist_ok=True)
    filename = drawings_dir / f"drawing_{time.time_ns()}.png"
    alpha = np.where(canvas.any(axis=2), 255, 0).astype(np.uint8)
    image = np.dstack((canvas, alpha))
    if not cv2.imwrite(str(filename), image):
        raise OSError("OpenCV could not write the drawing")
    return filename


def ring(frame, center, progress):
    cv2.ellipse(frame, center, (px(35), px(35)), -90, 0, 360 * progress, (0, 255, 255), px(4), cv2.LINE_AA)


def arc(r, a0, a1, h):
    """Points on a circle of radius r around the bottom-left corner, angles in degrees from the bottom edge."""
    return [(int(r * math.cos(math.radians(a))), int(h - r * math.sin(math.radians(a)))) for a in np.linspace(a0, a1, 8)]


def draw_menu(frame, selected):
    """Quarter ring in the bottom-left corner: red along the left edge down to violet along the bottom edge."""
    overlay = frame.copy()
    for i, color in enumerate(COLORS):
        top, bottom = 90 - 15 * i, 90 - 15 * (i + 1)
        outer = px(130 if i == selected else 120)  # the chosen slice sticks out a little
        slice_ = np.array(arc(outer, bottom, top, frame.shape[0]) + arc(px(50), top, bottom, frame.shape[0]), np.int32)
        cv2.fillPoly(overlay, [slice_], color, cv2.LINE_AA)
        if i == selected:
            cv2.polylines(overlay, [slice_], True, (255, 255, 255), px(2), cv2.LINE_AA)
    cv2.addWeighted(overlay, 0.8, frame, 0.2, 0, frame)


HELP = [
    "WAND on/off: right fist, hold 0.7s",
    "DRAW: right index finger up",
    "ERASE: right index + middle up, together",
    "ERASER SIZE: [ smaller, ] larger",
    "SKELETON: h = show/hide hand tracking",
    "MIRROR: m = flip the canvas",
    "CLEAR: both palms open, hold 1s",
    "UNDO: u = remove the last stroke",
    "SAVE: s = transparent PNG",
    "GLOW: g = soft halo",
    "RAINBOW: w = cycle brush colours",
    "BACKGROUND: b = camera / dark / whiteboard",
    "RECORD: r = start/stop MP4",
    "RESTART: R = restart app",
    "BRUSH SIZE: left thumb + index pinch",
    "   (other 3 fingers folded)",
    "CALIBRATE: k, close then open pinch",
    "TUTORIAL: t = show tutorial again",
    "COLOR: left pinky only up,",
    "   tilt it left/right to pick",
    "q = quit    spacebar = clear",
]
TUTORIAL = [
    "Welcome to MahiKamay",
    "Hold a right fist to switch the wand on.",
    "Point with your right index finger to draw.",
    "Pinch with your left hand to change brush size.",
    "Press ? or hover the bottom-left icon for help.",
]
mouse = (-1, -1)


def parse_args():
    parser = argparse.ArgumentParser(description="Draw in the air with hand gestures.")
    parser.add_argument(
        "--camera", type=int, default=CAMERA_INDEX,
        help=f"camera device number (default: {CAMERA_INDEX})",
    )
    return parser.parse_args()


def on_mouse(event, x, y, flags, param):
    global mouse
    mouse = (x, y) if event == cv2.EVENT_MOUSEMOVE else (-1, -1)


def draw_help(frame):
    """A hollow ? icon in the bottom-left corner; hovering it shows the instructions."""
    k = frame.shape[1] / 640  # layout was designed for a 640-wide frame
    center, r = (int(20 * k), frame.shape[0] - int(20 * k)), int(12 * k)
    white = (255, 255, 255)
    cv2.circle(frame, center, r, white, max(int(1.5 * k), 1), cv2.LINE_AA)
    (tw, th), _ = cv2.getTextSize("?", cv2.FONT_HERSHEY_SIMPLEX, 0.5 * k, 2)
    cv2.putText(
        frame, "?", (center[0] - tw // 2, center[1] + th // 2),
        cv2.FONT_HERSHEY_SIMPLEX, 0.5 * k, white, max(int(1.5 * k), 1), cv2.LINE_AA,
    )
    if math.dist(mouse, center) <= r:
        margin = max(int(8 * k), 4)
        x0 = margin
        y1 = max(margin, center[1] - r - margin)
        panel_height = int((len(HELP) * 22 + 16) * k)
        y0 = max(margin, y1 - panel_height)
        x1 = min(frame.shape[1] - margin, x0 + int(330 * k))
        frame[y0:y1, x0:x1] //= 3  # darken the area behind the text
        for i, line in enumerate(HELP):
            cv2.putText(
                frame, line, (x0 + int(10 * k), y0 + int((28 + i * 22) * k)),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5 * k, white, 1, cv2.LINE_AA,
            )


def draw_tutorial(frame, until):
    """Show a translucent first-run guide that fades away on its own."""
    remaining = until - time.time()
    if remaining <= 0:
        return
    fade = min(remaining / TUTORIAL_SECS, 1.0)
    k = frame.shape[1] / 640
    overlay = frame.copy()
    width_ = int(500 * k)
    height_ = int((len(TUTORIAL) * 30 + 34) * k)
    x, y = (frame.shape[1] - width_) // 2, int(45 * k)
    cv2.rectangle(overlay, (x, y), (x + width_, y + height_), (20, 20, 20), cv2.FILLED)
    cv2.addWeighted(overlay, 0.8 * fade, frame, 1 - 0.8 * fade, 0, frame)
    for i, line in enumerate(TUTORIAL):
        size = 0.7 if i == 0 else 0.52
        cv2.putText(frame, line, (x + int(18 * k), y + int((30 + i * 30) * k)),
                    cv2.FONT_HERSHEY_SIMPLEX, size * k, (255, 255, 255), px(1), cv2.LINE_AA)


def draw_toggle_flash(frame, until, color):
    """Briefly tint the frame edge so a wand toggle is unmistakable."""
    remaining = until - time.time()
    if remaining <= 0:
        return
    alpha = min(remaining / TOGGLE_FLASH_SECS, 1.0)
    overlay = frame.copy()
    cv2.rectangle(
        overlay, (0, 0), (frame.shape[1] - 1, frame.shape[0] - 1),
        color, max(px(8 * alpha), 1), cv2.LINE_AA,
    )
    cv2.addWeighted(overlay, 0.7 * alpha, frame, 1 - 0.7 * alpha, 0, frame)


args = parse_args()
cap = cv2.VideoCapture(args.camera)
if not cap.isOpened():
    print(
        f"Could not open camera {args.camera}. "
        "Check that it is connected and not being used by another app, "
        "or try a different camera number with --camera N."
    )
    sys.exit(1)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_SIZE[0])
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_SIZE[1])
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) or CAMERA_SIZE[0]
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) or CAMERA_SIZE[1]
recorder = SessionRecorder(RECORDINGS_DIR, (width, height), RECORDING_FPS)
scale = width / 640
settings = load_settings()
tutorial_seen = settings["tutorial_seen"]
tutorial_until = time.time() + TUTORIAL_SECS if not tutorial_seen else 0
cv2.namedWindow(WINDOW, cv2.WINDOW_NORMAL)  # resizable: drag the corners to change the size
cv2.resizeWindow(WINDOW, width, height)
cv2.setMouseCallback(WINDOW, on_mouse)
tracker = HandTracker()
canvas = None
prev = None
strokes = []
redo_actions = []
current_stroke = None
current_erase = None
current_points = []
shape_hold_since = None
shape_locked = False
shape_anchor = None
save_message = ""
save_message_until = 0.0
restart_requested = False
show_skeleton = True
show_fps = False
show_glow = False
rainbow_mode = False
rainbow_hue = 0
background_mode = BACKGROUND_MODES[0]
frame_times = deque(maxlen=FPS_SAMPLE_LIMIT)
mirror_mode = False
wand = False
last_mode = "off"
latched = False  # stops one fist hold from toggling repeatedly
l_toggle_latched = False
toggle_flash_until = 0.0
toggle_flash_color = (0, 255, 0)
draw_armed = False
brush_size = settings["brush_size"]  # stored in 640-wide logical pixels
brush = brush_size * scale
brush_candidate = None
brush_candidate_since = None
brush_candidate_confirmed = False
smoothed_pinch_size = None
eraser_size = float(ERASE_RADIUS)
pinch_kind = None
adjustment_session = False
adjustment_last_seen = 0.0
pinch_min, pinch_max = settings["pinch_min"], settings["pinch_max"]
calibrating = False
calibration_started = 0.0
calibration_low = calibration_high = None
selected_color = settings["color_index"]
ink = COLORS[selected_color]  # current colour
pinky_angle = None  # smoothed tilt of the left pinky while the colour menu is open
tip_history = deque(maxlen=SMOOTHING_POINTS)
start = time.time()

while True:
    now = time.time()
    frame_times.append(now)
    while frame_times and now - frame_times[0] > FPS_WINDOW_SECS:
        frame_times.popleft()
    ok, frame = cap.read()
    if not ok:
        print("Camera frame could not be read; stopping the session.")
        break
    frame = cv2.flip(frame, 1)
    if canvas is None:
        canvas = np.zeros_like(frame)

    hands = tracker.detect(frame, (time.time() - start) * 1000)
    # The mirrored camera feed makes MediaPipe's handedness labels appear
    # opposite to the physical hands used by the controls.
    left, right = hands.get("Right"), hands.get("Left")

    # Left pinky only up: open the colour menu and pick by pinky tilt (the pinky being up also pauses brush size).
    # The pinky counts as up when extended in any direction, so it can point sideways to reach violet.
    pinky_only = pinky_only_pose(left)
    if pinky_only:
        tilt = math.degrees(math.atan2(left[17][1] - left[20][1], left[20][0] - left[17][0]))  # 90 = parallel to the left edge, 0 = parallel to the bottom edge
        pinky_angle = tilt if pinky_angle is None else pinky_angle + 0.3 * (tilt - pinky_angle)
        selected = int(np.clip((90 - np.clip(pinky_angle, 0, 90)) / 15, 0, 5))  # same angle as the menu: 90 = red, 0 = violet
        selected_color = selected
        ink = COLORS[selected_color]
    else:
        pinky_angle = None

    eraser_active = wand and eraser_pose(right)

    # Left hand: pinch thumb and index together or apart to preview a brush or eraser size.
    # The size commits only after the pinch position stays steady for a moment.
    adjustment_pose = fingers_down(left) and not pinky_only
    pinch = pinch_ratio(left)
    if calibrating and pinch is not None:
        calibration_low = pinch if calibration_low is None else min(calibration_low, pinch)
        calibration_high = pinch if calibration_high is None else max(calibration_high, pinch)
        if now - calibration_started >= CALIBRATION_SECS:
            if valid_pinch_bounds(calibration_low, calibration_high, PINCH_MIN_SPAN):
                pinch_min, pinch_max = calibration_low, calibration_high
                save_settings(brush_size, selected_color, True, pinch_min, pinch_max)
                save_message = "Pinch calibrated"
            else:
                save_message = "Move pinch wider and retry"
            save_message_until = now + 1.5
            calibrating = False
    if adjustment_pose:
        adjustment_last_seen = now
        if not adjustment_session:
            adjustment_session = True
            brush_candidate = None
            brush_candidate_since = None
            brush_candidate_confirmed = False
            smoothed_pinch_size = None
            pinch_kind = None
        active_kind = "eraser" if eraser_active else "brush"
        size_min, size_max = (MIN_ERASER, MAX_ERASER) if eraser_active else (MIN_BRUSH, MAX_BRUSH)
        target_size = pinch_size(pinch, pinch_min, pinch_max, size_min, size_max)
        smoothed_pinch_size = target_size if smoothed_pinch_size is None else smoothed_pinch_size + BRUSH_SMOOTHING * (target_size - smoothed_pinch_size)
        # Compare the smoothed value here. Comparing the raw target made small
        # tracking fluctuations restart the confirmation timer continuously.
        if active_kind != pinch_kind or brush_candidate is None or abs(smoothed_pinch_size - brush_candidate) > BRUSH_STABLE_TOLERANCE:
            pinch_kind = active_kind
            brush_candidate = smoothed_pinch_size
            brush_candidate_since = time.time()
            brush_candidate_confirmed = False
        elif not brush_candidate_confirmed and time.time() - brush_candidate_since >= BRUSH_CONFIRM_SECS:
            if eraser_active:
                eraser_size = brush_candidate
            else:
                brush_size = brush_candidate
                brush = brush_size * scale
            brush_candidate_confirmed = True
    elif not adjustment_session or now - adjustment_last_seen > RESIZE_LOSS_GRACE_SECS:
        adjustment_session = False
        brush_candidate = None
        brush_candidate_since = None
        brush_candidate_confirmed = False
        smoothed_pinch_size = None
        pinch_kind = None

    # Right hand: all the gestures.
    fist = fist_pose(right)
    both_palms = all(open_palm_pose(h) for h in (left, right))
    toggle = hold("fist", fist, TOGGLE_SECS)
    if toggle == 1 and not latched:
        wand, latched = not wand, True
        draw_armed = False
        toggle_flash_until = time.time() + TOGGLE_FLASH_SECS
        toggle_flash_color = (0, 255, 0) if wand else (0, 0, 255)
    elif toggle == 0:
        latched = False
    l_toggle = l_pose(right)
    if wand and l_toggle and not l_toggle_latched:
        wand, l_toggle_latched, draw_armed = False, True, False
        toggle_flash_until = time.time() + TOGGLE_FLASH_SECS
        toggle_flash_color = (0, 0, 255)
    elif l_toggle_latched and index_only_pose(right) and not thumb_extended(right):
        wand, l_toggle_latched, draw_armed = True, False, False
        toggle_flash_until = time.time() + TOGGLE_FLASH_SECS
        toggle_flash_color = (0, 255, 0)
    if wand and index_only_pose(right) and index_fully_extended(right):
        draw_armed = True
    mode = "eraser" if wand and eraser_pose(right) else "draw" if wand else "off"
    if mode != last_mode:
        if current_stroke:
            add_action(("stroke", current_stroke))
        if current_erase:
            add_action(("erase", current_erase))
            current_erase = None
        current_stroke = None
        current_points = []
        shape_hold_since = None
        shape_locked = False
        shape_anchor = None
        prev = None
        tip_history.clear()
        last_mode = mode
    eraser_active = mode == "eraser"
    effective_eraser_size = (
        brush_candidate
        if eraser_active and pinch_kind == "eraser" and brush_candidate is not None
        else eraser_size
    )
    clear = hold("clear", wand and both_palms, CLEAR_SECS)

    if clear == 1:
        canvas[:] = 0
        strokes.clear()
        redo_actions.clear()
        current_stroke = None
        current_erase = None
        current_points = []
        shape_hold_since = None
        shape_locked = False
        shape_anchor = None
    eraser = None
    if wand and eraser_active:  # point between the two fingertips
        eraser = mirror_point(((right[8][0] + right[12][0]) // 2, (right[8][1] + right[12][1]) // 2))
        eraser_radius = px(effective_eraser_size)
        cv2.circle(canvas, eraser, eraser_radius, 0, cv2.FILLED)
        if current_erase is None:
            current_erase = []
        current_erase.append((eraser, eraser_radius))
    pt = right[8] if wand and draw_armed and index_only_pose(right) else None
    if pt:
        pt = mirror_point(pt)
    cursor = None
    shape_waiting = False
    if shape_locked and pt:
        if shape_anchor and math.dist(pt, shape_anchor) > max(px(24), px(SHAPE_MIN_SIZE)):
            shape_locked = False
            shape_anchor = None
            current_points = []
            current_stroke = None
            prev = None
        else:
            pt = None
            shape_waiting = True
    if pt:
        tip_history.append(pt)
        smooth_pt = tuple(np.mean(tip_history, axis=0).astype(int))
        if prev is None:
            current_stroke = []
            current_points = [smooth_pt]
            shape_hold_since = None
        else:
            current_points.append(smooth_pt)
        if prev:
            thickness = int(brush)
            color = rainbow_color(rainbow_hue) if rainbow_mode else ink
            draw_brush_segment(canvas, prev, smooth_pt, color, thickness)
            current_stroke.append((prev, smooth_pt, color, thickness))
            if rainbow_mode:
                rainbow_hue = (rainbow_hue + RAINBOW_STEP) % 180
        prev = smooth_pt
        cursor = smooth_pt
        if len(current_points) >= SHAPE_MIN_POINTS:
            start_point = current_points[0]
            close_radius = max(px(24), px(SHAPE_MIN_SIZE))
            if math.dist(smooth_pt, start_point) <= close_radius:
                shape_hold_since = shape_hold_since or time.time()
                if time.time() - shape_hold_since >= SHAPE_HOLD_SECS:
                    clean_points = shape_points(current_points)
                    if clean_points is not None:
                        color = current_stroke[0][2] if current_stroke else ink
                        thickness = current_stroke[0][3] if current_stroke else int(brush)
                        current_stroke = stroke_segments(clean_points, color, thickness)
                        add_action(("stroke", current_stroke))
                        current_stroke = None
                        redraw_canvas(canvas, strokes)
                        save_message = "Shape polished!"
                        save_message_until = time.time() + 1.5
                        shape_locked = True
                        shape_anchor = start_point
                        shape_hold_since = None
                        current_points = []
                        prev = None
            else:
                shape_hold_since = None
    else:
        if current_stroke:
            add_action(("stroke", current_stroke))
            current_stroke = None
        current_points = []
        shape_hold_since = None
        if not shape_waiting:
            shape_locked = False
            shape_anchor = None
        tip_history.clear()
        prev = None

    frame = background_frame(frame, background_mode)
    drawn = canvas.any(axis=2)
    frame[drawn] = canvas[drawn]
    if show_glow:
        glow_segments = [
            segment
            for action in strokes + ([('stroke', current_stroke)] if current_stroke else [])
            if action[0] == "stroke"
            for segment in action[1]
        ]
        draw_glow(frame, glow_segments, GLOW_RADIUS, GLOW_ALPHA)
    if show_skeleton:
        for pts in hands.values():
            for a, b in HAND_LINES:
                cv2.line(frame, pts[a], pts[b], (0, 255, 0), px(2), cv2.LINE_AA)
            for p in pts:
                cv2.circle(frame, p, px(4), (0, 0, 255), cv2.FILLED, cv2.LINE_AA)
    if left:  # show the thumb-index line and the current brush size between the fingertips
        cv2.line(frame, left[4], left[8], (0, 255, 255), px(2), cv2.LINE_AA)
        mid = ((left[4][0] + left[8][0]) // 2, (left[4][1] + left[8][1]) // 2)
        preview_brush = effective_eraser_size * scale if eraser_active else (brush_candidate * scale if brush_candidate is not None else brush)
        preview_color = (255, 255, 255) if eraser_active else (rainbow_color(rainbow_hue) if rainbow_mode else ink)
        cv2.circle(frame, mid, max(int(preview_brush / 2), 1), preview_color, cv2.FILLED)
        if brush_candidate is not None and not brush_candidate_confirmed:
            progress = min((time.time() - brush_candidate_since) / BRUSH_CONFIRM_SECS, 1)
            ring(frame, mid, progress)
    if cursor:
        cursor_color = rainbow_color(rainbow_hue) if rainbow_mode else ink
        cv2.circle(frame, cursor, max(int(brush / 2), 1), cursor_color, cv2.FILLED, cv2.LINE_AA)
    if toggle:
        ring(frame, right[9], toggle)
    if 0 < clear < 1:
        for h in (left, right):
            ring(frame, h[9], clear)
    if eraser:
        cv2.circle(frame, eraser, px(effective_eraser_size), (255, 255, 255), px(2), cv2.LINE_AA)
    if pinky_angle is not None:
        draw_menu(frame, selected)
    if show_fps and len(frame_times) > 1:
        fps = (len(frame_times) - 1) / max(now - frame_times[0], 1e-6)
        fps_color = (0, 255, 0) if fps >= MIN_FPS else (0, 0, 255)
        cv2.putText(frame, f"FPS {fps:.0f}", (px(10), px(84)), cv2.FONT_HERSHEY_SIMPLEX, 0.6 * scale, fps_color, px(2), cv2.LINE_AA)
    label, label_color = ("WAND ON", (0, 255, 0)) if wand else ("WAND OFF", (0, 0, 255))
    cv2.putText(frame, label, (px(10), px(26)), cv2.FONT_HERSHEY_SIMPLEX, 0.65 * scale, label_color, px(1), cv2.LINE_AA)
    if recorder.active:
        cv2.putText(frame, "REC", (px(10), px(108)), cv2.FONT_HERSHEY_SIMPLEX, 0.6 * scale, (0, 0, 255), px(2), cv2.LINE_AA)
    if time.time() < save_message_until:
        cv2.putText(frame, save_message, (px(10), px(58)), cv2.FONT_HERSHEY_SIMPLEX, 0.6 * scale, (0, 255, 0), px(2), cv2.LINE_AA)
    draw_toggle_flash(frame, toggle_flash_until, toggle_flash_color)
    draw_tutorial(frame, tutorial_until)
    draw_help(frame)
    recorder.write(frame)
    cv2.imshow(WINDOW, frame)
    key = cv2.waitKey(1) & 0xFF
    if key == ord("q"):
        break
    if key == ord("R"):
        restart_requested = True
        break
    if key == ord("r"):
        try:
            if recorder.active:
                path = recorder.stop()
                save_message = f"Recording saved: {path.name}"
            else:
                recorder.start()
                save_message = "Recording on"
        except OSError:
            save_message = "Recording failed"
        save_message_until = time.time() + 1.5
    if key in (ord("h"), ord("H")):
        show_skeleton = not show_skeleton
    if key in (ord("f"), ord("F")):
        show_fps = not show_fps
    if key in (ord("g"), ord("G")):
        show_glow = not show_glow
        save_message = "Glow on" if show_glow else "Glow off"
        save_message_until = time.time() + 1.0
    if key in (ord("w"), ord("W")):
        rainbow_mode = not rainbow_mode
        save_message = "Rainbow on" if rainbow_mode else "Rainbow off"
        save_message_until = time.time() + 1.0
    if key in (ord("b"), ord("B")):
        background_mode = next_background(background_mode, BACKGROUND_MODES)
        save_message = f"Background: {background_mode}"
        save_message_until = time.time() + 1.0
    if key in (ord("m"), ord("M")):
        if current_stroke:
            add_action(("stroke", current_stroke))
            current_stroke = None
        if current_erase:
            add_action(("erase", current_erase))
            current_erase = None
        mirror_mode = not mirror_mode
        strokes[:] = mirror_actions(strokes)
        canvas[:] = cv2.flip(canvas, 1)
        current_points = []
        shape_hold_since = None
        shape_locked = False
        shape_anchor = None
        prev = None
        tip_history.clear()
        save_message = "Mirror on" if mirror_mode else "Mirror off"
        save_message_until = time.time() + 1.0
    if key in (ord("k"), ord("K")):
        calibrating = True
        calibration_started = time.time()
        calibration_low = calibration_high = None
        save_message = "Pinch calibration: close, then open"
        save_message_until = time.time() + CALIBRATION_SECS
    if key in (ord("t"), ord("T")):
        tutorial_until = time.time() + TUTORIAL_SECS
    if key in (ord(" "), ord("c"), ord("C")):
        canvas[:] = 0
        strokes.clear()
        redo_actions.clear()
        current_stroke = None
        current_erase = None
        current_points = []
        shape_hold_since = None
        shape_locked = False
        shape_anchor = None
    if key == ord("s"):
        try:
            save_drawing(canvas)
            save_message = "Saved!"
        except OSError:
            save_message = "Save failed"
        save_message_until = time.time() + 1.5
    if key == ord("["):
        eraser_size = max(MIN_ERASER, eraser_size - ERASER_STEP)
        save_message = f"Eraser: {round(eraser_size)}px"
        save_message_until = time.time() + 1.0
    if key == ord("]"):
        eraser_size = min(MAX_ERASER, eraser_size + ERASER_STEP)
        save_message = f"Eraser: {round(eraser_size)}px"
        save_message_until = time.time() + 1.0
    if key == ord("u"):
        if current_stroke:
            add_action(("stroke", current_stroke))
            current_stroke = None
        if current_erase:
            add_action(("erase", current_erase))
            current_erase = None
        if strokes:
            redo_actions.append(strokes.pop())
            redraw_canvas(canvas, strokes)
        prev = None
        tip_history.clear()
    if key == ord("y") and redo_actions:
        strokes.append(redo_actions.pop())
        redraw_canvas(canvas, strokes)
        save_message = "Redone"
        save_message_until = time.time() + 1.0
        prev = None
        tip_history.clear()

save_settings(brush_size, selected_color, True, pinch_min, pinch_max)
recorder.stop()
cap.release()
cv2.destroyAllWindows()
if restart_requested:
    os.execv(sys.executable, [sys.executable, *sys.argv])
