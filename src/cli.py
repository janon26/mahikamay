import argparse
from pathlib import Path

from config import CAMERA_INDEX, DRAWINGS_DIR, RECORDINGS_DIR


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Draw in the air with hand gestures.",
        epilog=(
            "Examples: python src/main.py --camera 1 | "
            "python src/main.py --drawings-dir exports/drawings"
        ),
    )
    parser.add_argument(
        "--camera", type=int, default=CAMERA_INDEX,
        help=f"camera device number (default: {CAMERA_INDEX})",
    )
    parser.add_argument(
        "--drawings-dir", type=Path, default=DRAWINGS_DIR,
        help="folder for transparent PNG drawings",
    )
    parser.add_argument(
        "--recordings-dir", type=Path, default=RECORDINGS_DIR,
        help="folder for MP4 session recordings",
    )
    parser.add_argument(
        "--reset-settings", action="store_true",
        help="restore default brush, colour, tutorial, and pinch settings",
    )
    return parser.parse_args(argv)
