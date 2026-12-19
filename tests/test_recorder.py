import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from recorder import SessionRecorder  # noqa: E402


class RecorderTests(unittest.TestCase):
    def test_settings_are_normalized(self):
        recorder = SessionRecorder("recordings", (640.9, 480.1), 29)
        self.assertEqual(recorder.size, (640, 480))
        self.assertEqual(recorder.fps, 29.0)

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
        video_writer.assert_called_once()

    @patch("recorder.cv2.VideoWriter")
    def test_write_ignores_missing_frames(self, video_writer):
        video_writer.return_value.isOpened.return_value = True
        with tempfile.TemporaryDirectory() as folder:
            recorder = SessionRecorder(folder, (640, 480))
            recorder.start()
            recorder.write(None)
        video_writer.return_value.write.assert_not_called()

    @patch("recorder.cv2.VideoWriter")
    def test_start_rejects_unavailable_writer(self, video_writer):
        video_writer.return_value.isOpened.return_value = False
        with tempfile.TemporaryDirectory() as folder:
            recorder = SessionRecorder(folder, (640, 480))
            with self.assertRaises(OSError):
                recorder.start()
            self.assertEqual(list(Path(folder).iterdir()), [])

    @patch("recorder.cv2.VideoWriter")
    def test_start_does_not_replace_an_active_recording(self, video_writer):
        video_writer.return_value.isOpened.return_value = True
        with tempfile.TemporaryDirectory() as folder:
            recorder = SessionRecorder(folder, (640, 480))
            first = recorder.start()
            self.assertEqual(recorder.start(), first)
        video_writer.assert_called_once()

    @patch("recorder.time.time_ns", return_value=123)
    @patch("recorder.cv2.VideoWriter")
    def test_start_chooses_an_unused_filename(self, video_writer, _time_ns):
        video_writer.return_value.isOpened.return_value = True
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "session_123.mp4").touch()
            recorder = SessionRecorder(folder, (640, 480))
            path = recorder.start()

        self.assertEqual(path.name, "session_123_1.mp4")

    @patch("recorder.time.time_ns", return_value=123)
    @patch("recorder.cv2.VideoWriter")
    def test_start_skips_multiple_occupied_names(self, video_writer, _time_ns):
        video_writer.return_value.isOpened.return_value = True
        with tempfile.TemporaryDirectory() as folder:
            for name in ("session_123.mp4", "session_123_1.mp4"):
                Path(folder, name).touch()
            path = SessionRecorder(folder, (640, 480)).start()

        self.assertEqual(path.name, "session_123_2.mp4")

    @patch("recorder.cv2.VideoWriter")
    def test_output_folder_is_created_and_stop_is_safe_twice(self, video_writer):
        video_writer.return_value.isOpened.return_value = True
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "nested" / "recordings"
            recorder = SessionRecorder(output, (640, 480))
            recorder.start()
            recorder.stop()
            self.assertIsNone(recorder.stop())
            self.assertTrue(output.is_dir())

    @patch("recorder.cv2.VideoWriter")
    def test_stop_clears_active_state_before_release(self, video_writer):
        writer = video_writer.return_value
        writer.isOpened.return_value = True
        def fail_release():
            self.assertFalse(recorder.active)
            raise RuntimeError("release failed")
        writer.release.side_effect = fail_release
        with tempfile.TemporaryDirectory() as folder:
            recorder = SessionRecorder(folder, (640, 480))
            recorder.start()
            with self.assertRaises(RuntimeError):
                recorder.stop()


if __name__ == "__main__":
    unittest.main()
