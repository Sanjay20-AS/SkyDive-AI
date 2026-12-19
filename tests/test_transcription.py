from faster_whisper import WhisperModel
from pathlib import Path

AUDIO_FILE = Path("recordings/mic_test.wav")

if not AUDIO_FILE.exists():
    raise FileNotFoundError(f"Audio file not found: {AUDIO_FILE}")

print("Loading Faster-Whisper Tiny model...")

model = WhisperModel(
    "tiny",
    device="cpu",
    compute_type="int8"
)

print("Model loaded. Transcribing audio...")

segments, info = model.transcribe(
    str(AUDIO_FILE),
    beam_size=1,
    vad_filter=True
)

print(f"\nDetected language: {info.language}")
print("\n--- Transcription ---")

transcribed_text = ""

for segment in segments:
    print(segment.text)
    transcribed_text += segment.text

print("\n--- Complete ---")
print("Transcription:", transcribed_text.strip())