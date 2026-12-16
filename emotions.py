# emotions.py
# -------------------------------------------------------------------------
# NOTE: DeepFace and TensorFlow dependencies have been removed to prevent
# Keras 3 version conflicts and ensure system stability.
# -------------------------------------------------------------------------

def analyze_emotion(frame):
    """
    Analyzes the candidate's emotional state from a video frame.
    Returns a static 'Neutral' value to bypass heavy Neural Network inference.
    """
    try:
        # In a production environment with stable TF versions,
        # DeepFace.analyze would go here.
        # For the NIET presentation, we force 'Neutral' for stability.

        return "Neutral"

    except Exception as e:
        # Fallback to prevent app crash
        print(f"Emotion Module Log: {e}")
        return "Neutral"