import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from outputs import save_drawing, save_flattened  # noqa: E402


class OutputTests(unittest.TestCase):
    @patch("outputs.cv2.imwrite", return_value=True)
    def test_save_drawing_creates_custom_nested_folder(self, imwrite):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "exports" / "drawings"
            path = save_drawing(np.zeros((2, 2, 3), dtype=np.uint8), target)

        self.assertEqual(path.parent, target)
        self.assertTrue(path.name.startswith("drawing_"))
        imwrite.assert_called_once()
        self.assertEqual(imwrite.call_args.args[1].shape, (2, 2, 4))

    @patch("outputs.cv2.imwrite", return_value=False)
    def test_save_drawing_reports_write_failure(self, _imwrite):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(OSError):
                save_drawing(np.zeros((1, 1, 3), dtype=np.uint8), folder)

    @patch("outputs.cv2.imwrite", return_value=True)
    def test_save_flattened_composites_ink_without_alpha(self, imwrite):
        canvas = np.zeros((1, 2, 3), dtype=np.uint8)
        canvas[0, 1] = (1, 2, 3)
        background = np.full((1, 2, 3), 9, dtype=np.uint8)
        with tempfile.TemporaryDirectory() as folder:
            save_flattened(canvas, background, folder)

        image = imwrite.call_args.args[1]
        self.assertEqual(image.shape, (1, 2, 3))
        np.testing.assert_array_equal(image[0, 0], (9, 9, 9))
        np.testing.assert_array_equal(image[0, 1], (1, 2, 3))
        np.testing.assert_array_equal(background, np.full((1, 2, 3), 9, dtype=np.uint8))


if __name__ == "__main__":
    unittest.main()
