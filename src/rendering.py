import cv2
import numpy as np


def background_frame(camera, mode):
    """Return the selected display background without changing the camera frame."""
    if mode == "dark":
        return np.zeros_like(camera)
    if mode == "whiteboard":
        return np.full_like(camera, 255)
    return camera.copy()


def next_background(mode, modes):
    """Cycle to the next background mode."""
    if not modes:
        return mode
    try:
        index = modes.index(mode)
    except ValueError:
        index = -1
    return modes[(index + 1) % len(modes)]


def rainbow_color(hue):
    """Return an OpenCV BGR colour for a hue on OpenCV's 0..179 scale."""
    pixel = np.uint8([[[hue % 180, 255, 255]]])
    return tuple(int(channel) for channel in cv2.cvtColor(pixel, cv2.COLOR_HSV2BGR)[0, 0])


def draw_glow(frame, segments, radius=18, alpha=0.45):
    """Overlay a soft halo for stroke segments without changing the drawing data."""
    if not segments:
        return
    halo = np.zeros_like(frame)
    for start, end, color, thickness in segments:
        cv2.line(halo, start, end, color, thickness + radius, cv2.LINE_AA)
    halo = cv2.GaussianBlur(halo, (0, 0), radius / 2)
    cv2.addWeighted(frame, 1.0, halo, alpha, 0, frame)
