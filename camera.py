import time


def capture_single_frame():
    """Optional local OpenCV camera snapshot (web UI uses browser WebRTC camera)."""
    try:
        import cv2
    except ImportError:
        return None

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        return None

    time.sleep(0.3)
    ret, frame = cap.read()
    cap.release()
    return frame if ret else None
