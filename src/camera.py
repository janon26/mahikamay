import cv2


def open_camera(index, size):
    cap = cv2.VideoCapture(index)
    if not cap.isOpened():
        cap.release()
        raise OSError(f"Could not open camera {index}")
    try:
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, size[0])
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, size[1])
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) or size[0]
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) or size[1]
    except Exception:
        cap.release()
        raise
    return cap, width, height


def reconnect_camera(cap, index, size):
    """Release a lost capture and open the requested camera again."""
    cap.release()
    return open_camera(index, size)
