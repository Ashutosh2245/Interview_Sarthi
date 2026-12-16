# emotions.py
# -------------------------------------------------------------------------
# Lightweight Emotion Analysis module for Interview Sarthi.
# Avoids heavy TensorFlow/Keras dependencies for fast cloud deployment.
# -------------------------------------------------------------------------


def analyze_emotion(frame=None):
    """
    Analyzes the candidate's emotional state from a video frame.
    Returns 'Neutral' as a stable baseline when neural inference is disabled.
    """
    try:
        return "Neutral"
    except Exception as e:
        print(f"Emotion Module Log: {e}")
        return "Neutral"
