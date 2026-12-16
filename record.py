import os
import uuid
import sounddevice as sd
from scipy.io.wavfile import write
import streamlit as st

AUDIO_TEMP_DIR = "temp_audio"


def record_audio(duration=30, fs=44100):
    """Records audio into temp_audio/ with a unique filename and error handling."""
    os.makedirs(AUDIO_TEMP_DIR, exist_ok=True)
    unique_id = uuid.uuid4().hex[:8]
    filename = os.path.join(AUDIO_TEMP_DIR, f"interview_audio_{unique_id}.wav")

    try:
        st.info(f"🎤 Recording in progress for {duration} seconds...")

        devices = sd.query_devices()
        if not devices:
            st.error("No Microphone found!")
            return None

        recording = sd.rec(
            int(duration * fs),
            samplerate=fs,
            channels=1,
            dtype="int16",
        )
        sd.wait()

        write(filename, fs, recording)

        if os.path.exists(filename) and os.path.getsize(filename) > 1000:
            return filename
        return None

    except Exception as e:
        st.error(f"Recording Error: {str(e)}")
        return None


def cleanup_audio(filename):
    """Safely removes a temporary recorded audio file."""
    if filename and os.path.exists(filename):
        try:
            os.remove(filename)
        except Exception:
            pass
