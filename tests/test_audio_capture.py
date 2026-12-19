
import time
import numpy as np

from pathlib import Path
from scipy.io.wavfile import write

from backend.voice.audio_capture import AudioCapture


capture = AudioCapture(
    sample_rate=16000,
    chunk_duration=2,
    device_id=1
)

capture.start()

try:
    print("Speak continuously for 10 seconds...")

    for second in range(10):
        time.sleep(1)

        print(
            f"Second {second + 1}: "
            f"Chunks captured = {capture.chunks_captured}, "
            f"Queue size = {capture.audio_queue.qsize()}"
        )

finally:
    capture.stop()

print("\n--- Audio Capture Report ---")
print(capture.get_stats())

print("\nCombining captured audio chunks...")

audio_chunks = []

while not capture.audio_queue.empty():
    chunk = capture.audio_queue.get()
    audio_chunks.append(chunk)

    print(
        "Chunk shape:", chunk.shape,
        "| Data type:", chunk.dtype,
        "| Duration:", len(chunk) / capture.sample_rate
    )

if audio_chunks:
    complete_audio = np.concatenate(
        audio_chunks,
        axis=0
    )

    output_dir = Path("recordings")
    output_dir.mkdir(exist_ok=True)

    output_file = output_dir / "stream_complete.wav"

    write(
        output_file,
        capture.sample_rate,
        complete_audio
    )

    print("\n--- Recording Saved ---")
    print("File:", output_file)
    print("Total samples:", len(complete_audio))
    print(
        "Total duration:",
        round(len(complete_audio) / capture.sample_rate, 2),
        "seconds"
    )

else:
    print("No audio chunks were captured.")
