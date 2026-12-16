import cv2
import numpy as np

# Load Pre-trained MobileNet-SSD for Object Detection
MODEL_PROTO = "deploy.prototxt"
MODEL_WEIGHTS = "mobilenet_iter_73000.caffemodel"
CLASSES = ["background", "person", "cell phone", "laptop", "book"]


def run_ai_proctoring(frame):
    """
    Detects Mobile Phones and counts people in the frame.
    Returns: (list: Violations, int: Person Count)
    """
    violations = []
    h, w = frame.shape[:2]

    # 1. Load DNN Model
    net = cv2.dnn.readNetFromCaffe(MODEL_PROTO, MODEL_WEIGHTS)
    blob = cv2.dnn.blobFromImage(cv2.resize(frame, (300, 300)), 0.007843, (300, 300), 127.5)
    net.setInput(blob)
    detections = net.forward()

    person_count = 0
    for i in range(detections.shape[2]):
        confidence = detections[0, 0, i, 2]
        if confidence > 0.6:  # Threshold
            idx = int(detections[0, 0, i, 1])
            label = CLASSES[idx] if idx < len(CLASSES) else "unknown"

            if label == "person":
                person_count += 1
            if label == "cell phone":
                violations.append("Unauthorized Device: Mobile Phone Detected")
            if label == "book":
                violations.append("Resource Violation: Book/Notes Detected")

    # 2. Logic for Multi-person flag
    if person_count > 1:
        violations.append(f"Security Alert: {person_count} People Detected in Frame")

    return violations, person_count