import cv2
import streamlit as st
import time
import numpy as np


def capture_single_frame():
    """
    Snapshot Function: Capture a single frame for Identity/Emotion check.
    """
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        return None

    # Give camera a moment to adjust brightness
    time.sleep(0.5)
    ret, frame = cap.read()
    cap.release()

    if ret:
        return frame
    return None


def run_ai_proctoring(duration=30):
    """
    Advanced Proctoring: Analyzes focus, center alignment, and eye contact.
    Returns: (focus_score, violations_list)
    """
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        st.error("❌ Hardware Error: Camera not found.")
        return 0.0, ["Camera Not Found"]

    placeholder = st.empty()
    start_time = time.time()

    # Metrics
    frames_with_face = 0
    total_frames = 0
    eye_contact_frames = 0
    centered_frames = 0
    violations = []

    try:
        while time.time() - start_time < duration:
            ret, frame = cap.read()
            if not ret: break

            frame = cv2.flip(frame, 1)
            h, w, _ = frame.shape
            center_x, center_y = w // 2, h // 2

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            gray = cv2.equalizeHist(gray)
            faces = face_cascade.detectMultiScale(gray, 1.3, 5)

            total_frames += 1
            status_color = (0, 0, 255)
            info_text = "⚠️ ALERT: FACE NOT CENTERED / NOT FOUND"

            if len(faces) == 1:
                frames_with_face += 1
                for (x, y, fw, fh) in faces:
                    fx, fy = x + fw // 2, y + fh // 2
                    is_centered = abs(fx - center_x) < (w * 0.2) and abs(fy - center_y) < (h * 0.2)

                    if is_centered:
                        centered_frames += 1
                        status_color = (0, 255, 0)
                        info_text = "✅ POSTURE: PERFECT"
                    else:
                        status_color = (0, 165, 255)
                        info_text = "⚠️ PLEASE CENTER YOUR FACE"
                        if "Off-Center" not in violations: violations.append("Off-Center")

                    cv2.rectangle(frame, (x, y), (x + fw, y + fh), status_color, 2)

                    # Eye Detection
                    roi_gray = gray[y:y + fh, x:x + fw]
                    eyes = eye_cascade.detectMultiScale(roi_gray, 1.1, 10)
                    if len(eyes) >= 2:
                        eye_contact_frames += 1
                        cv2.putText(frame, "EYE CONTACT: OK", (x, y - 10),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

            elif len(faces) > 1:
                info_text = "🚫 MULTIPLE FACES DETECTED"
                if "Multiple Faces" not in violations: violations.append("Multiple Faces")

            elif len(faces) == 0:
                if "No Face Detected" not in violations: violations.append("No Face Detected")

            # UI OVERLAY
            time_left = int(duration - (time.time() - start_time))
            cv2.rectangle(frame, (0, 0), (w, 50), (0, 0, 0), -1)
            cv2.putText(frame, f"TIME: {time_left}s | {info_text}", (20, 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

            placeholder.image(frame, channels="BGR", use_container_width=True)

    except Exception as e:
        st.error(f"Logic Error: {str(e)}")
    finally:
        cap.release()
        placeholder.empty()

    if total_frames == 0: return 0.0, violations

    # Weighted Score
    score = (
            (frames_with_face / total_frames) * 0.5 +
            (eye_contact_frames / total_frames) * 0.3 +
            (centered_frames / total_frames) * 0.2
    )

    return min(score, 1.0), list(set(violations))