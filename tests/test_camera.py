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
        with self.assertRaises(OSError):
            open_camera(4, (640, 480))
        cap.release.assert_called_once()


if __name__ == "__main__":
    unittest.main()
