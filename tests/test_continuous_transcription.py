
import time

from pathlib import Path
from scipy.io.wavfile import write

from backend.voice.audio_capture import AudioCapture
from backend.voice.transcription import TranscriptionWorker


capture = AudioCapture(
    sample_rate=16000,
    chunk_duration=5,
    device_id=1,
    overlap_duration=1
)

print("Initializing transcription worker...")

transcriber = TranscriptionWorker(
    audio_queue=capture.audio_queue,
    model_size="tiny"
)

transcriber.start()
capture.start()

try:
    print("\nSpeak into your microphone for 20 seconds.")
    print("Try speaking complete sentences.\n")

    time.sleep(20)

finally:
    capture.stop()

    print("\nMicrophone stopped. Waiting for transcription...")

    # Wait until all queued audio has been processed
    capture.audio_queue.join()

    transcriber.stop()


print("\n--- Audio Capture Report ---")
print(capture.get_stats())


print("\n--- Transcription Results ---")

for index, text in enumerate(
    transcriber.get_transcriptions(),
    start=1
):
    print(f"Chunk {index}: {text}")

print("\n--- Final Merged Transcript ---")
print(transcriber.get_final_transcript())