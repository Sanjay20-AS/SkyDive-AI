
from faster_whisper import WhisperModel

AUDIO_FILE = "recordings/stream_complete.wav"

print("Loading Faster-Whisper Tiny model...")

model = WhisperModel(
    "tiny",
    device="cpu",
    compute_type="int8"
)

print("Transcribing complete streamed recording...")

segments, info = model.transcribe(
    AUDIO_FILE,
    language="en",
    beam_size=1,
    vad_filter=True,
    condition_on_previous_text=False
)

print("\n--- Transcription ---")

for segment in segments:
    print(segment.text)

print("\nDetected language:", info.language)
print("Transcription complete.")
