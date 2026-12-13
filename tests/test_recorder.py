import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from recorder import SessionRecorder  # noqa: E402


class RecorderTests(unittest.TestCase):
    @patch("recorder.cv2.VideoWriter")
    def test_start_write_and_stop(self, video_writer):
        writer = video_writer.return_value
        writer.isOpened.return_value = True
        with tempfile.TemporaryDirectory() as folder:
            recorder = SessionRecorder(folder, (640, 480))
            path = recorder.start()
            recorder.write("frame")
            stopped = recorder.stop()

        self.assertTrue(recorder.active is False)
        self.assertEqual(stopped, path)
        writer.write.assert_called_once_with("frame")
        writer.release.assert_called_once()
        self.assertTrue(str(path).endswith(".mp4"))

    @patch("recorder.cv2.VideoWriter")
    def test_start_rejects_unavailable_writer(self, video_writer):
        video_writer.return_value.isOpened.return_value = False
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(OSError):
                SessionRecorder(folder, (640, 480)).start()

    @patch("recorder.cv2.VideoWriter")
    def test_start_does_not_replace_an_active_recording(self, video_writer):
        video_writer.return_value.isOpened.return_value = True
        with tempfile.TemporaryDirectory() as folder:
            recorder = SessionRecorder(folder, (640, 480))
            first = recorder.start()
            self.assertEqual(recorder.start(), first)
        video_writer.assert_called_once()


if __name__ == "__main__":
    unittest.main()
