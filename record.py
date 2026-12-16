import os
import tempfile
import uuid

AUDIO_TEMP_DIR = os.path.join(tempfile.gettempdir(), "sarthi_temp_audio")


def record_audio(duration=30, fs=44100):
    """Local microphone recording helper (optional, browser MediaRecorder used in web UI)."""
    try:
        import sounddevice as sd
        from scipy.io.wavfile import write
    except ImportError:
        return None

    os.makedirs(AUDIO_TEMP_DIR, exist_ok=True)
    unique_id = uuid.uuid4().hex[:8]
    filename = os.path.join(AUDIO_TEMP_DIR, f"sarthi_audio_{unique_id}.wav")

    try:
        devices = sd.query_devices()
        if not devices:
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
    except Exception:
        return None


def cleanup_audio(filename):
    """Safely removes a temporary recorded audio file."""
    if filename and os.path.exists(filename):
        try:
            os.remove(filename)
        except Exception:
            pass
