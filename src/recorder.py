from pathlib import Path
import time

import cv2

from config import RECORDING_CODEC


class SessionRecorder:
    """Write display frames to an MP4 file while recording is enabled."""

    def __init__(self, folder, size, fps=30):
        self.folder = Path(folder)
        self.size = tuple(map(int, size))
        self.fps = float(fps)
        self.writer = None
        self.path = None

    @property
    def active(self):
        return self.writer is not None

    def start(self):
        if self.active:
            return self.path
        self.folder.mkdir(parents=True, exist_ok=True)
        self.path = self._next_path()
        try:
            writer = cv2.VideoWriter(
                str(self.path), cv2.VideoWriter_fourcc(*RECORDING_CODEC), self.fps, self.size
            )
        except Exception:
            self.path.unlink(missing_ok=True)
            self.path = None
            raise
        if not writer.isOpened():
            writer.release()
            self.path.unlink(missing_ok=True)
            self.path = None
            raise OSError("OpenCV could not create the recording")
        self.writer = writer
        return self.path

    def _next_path(self):
        stem = self.folder / f"session_{time.time_ns()}"
        path = stem.with_suffix(".mp4")
        suffix = 1
        while path.exists():
            path = stem.with_name(f"{stem.name}_{suffix}").with_suffix(".mp4")
            suffix += 1
        return path

    def write(self, frame):
        if self.writer is not None and frame is not None:
            self.writer.write(frame)

    def stop(self):
        if self.writer is not None:
            writer, self.writer = self.writer, None
            writer.release()
        path, self.path = self.path, None
        return path
