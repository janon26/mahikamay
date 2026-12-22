import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from camera import open_camera  # noqa: E402


class CameraTests(unittest.TestCase):
    @patch("camera.cv2.VideoCapture")
    def test_camera_uses_requested_size_and_reports_actual_size(self, video_capture):
        cap = video_capture.return_value
        cap.isOpened.return_value = True
        cap.get.side_effect = [1280, 720]
        opened, width, height = open_camera(2, (640, 480))
        self.assertIs(opened, cap)
        self.assertEqual((width, height), (1280, 720))
        video_capture.assert_called_once_with(2)
        self.assertEqual(cap.set.call_count, 2)

    @patch("camera.cv2.VideoCapture")
    def test_unavailable_camera_is_released(self, video_capture):
        cap = video_capture.return_value
        cap.isOpened.return_value = False
        with self.assertRaisesRegex(OSError, "Could not open camera 4"):
            open_camera(4, (640, 480))
        cap.release.assert_called_once()
        cap.set.assert_not_called()
        cap.get.assert_not_called()

    @patch("camera.cv2.VideoCapture")
    def test_camera_setup_failure_is_released(self, video_capture):
        cap = video_capture.return_value
        cap.isOpened.return_value = True
        cap.set.side_effect = RuntimeError("backend failure")
        with self.assertRaisesRegex(RuntimeError, "backend failure"):
            open_camera(1, (640, 480))
        cap.release.assert_called_once()

    @patch("camera.open_camera")
    def test_reconnect_releases_old_capture(self, open_camera):
        from camera import reconnect_camera

        old_cap = unittest.mock.Mock()
        new_cap = unittest.mock.Mock()
        events = []
        old_cap.release.side_effect = lambda: events.append("release")
        open_camera.side_effect = lambda *args: (events.append("open"), (new_cap, 640, 480))[1]
        self.assertEqual(reconnect_camera(old_cap, 0, (640, 480)), (new_cap, 640, 480))
        old_cap.release.assert_called_once()
        open_camera.assert_called_once_with(0, (640, 480))
        self.assertEqual(events, ["release", "open"])

    @patch("camera.open_camera", side_effect=OSError("camera unavailable"))
    def test_reconnect_reports_a_failed_retry(self, open_camera):
        from camera import reconnect_camera

        old_cap = unittest.mock.Mock()
        with self.assertRaisesRegex(OSError, "camera unavailable"):
            reconnect_camera(old_cap, 3, (640, 480))
        old_cap.release.assert_called_once()
        open_camera.assert_called_once_with(3, (640, 480))


if __name__ == "__main__":
    unittest.main()
