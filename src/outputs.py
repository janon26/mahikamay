"""Helpers for writing user-generated output files."""

from pathlib import Path
import time

import cv2
import numpy as np


def save_drawing(canvas, folder):
    """Save the ink as a transparent PNG, leaving the empty canvas transparent."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    filename = folder / f"drawing_{time.time_ns()}.png"
    alpha = np.where(canvas.any(axis=2), 255, 0).astype(np.uint8)
    if not cv2.imwrite(str(filename), np.dstack((canvas, alpha))):
        raise OSError("OpenCV could not write the drawing")
    return filename
