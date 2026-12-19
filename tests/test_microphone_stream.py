
import sounddevice as sd
import time

DEVICE_ID = 1
SAMPLE_RATE = 16000

callback_count = 0
total_frames = 0


def audio_callback(indata, frames, time_info, status):
    global callback_count, total_frames

    callback_count += 1
    total_frames += frames

    if status:
        print("Stream status:", status)


print("Starting native microphone stream...")

try:
    with sd.InputStream(
        device=DEVICE_ID,
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="int16",
        blocksize=1024,
        callback=audio_callback
    ):
        for second in range(10):
            time.sleep(1)

            print(
                f"Second {second + 1}: "
                f"Callbacks = {callback_count}, "
                f"Frames = {total_frames}"
            )

except Exception as error:
    print("Stream error:", error)


print("\n--- Microphone Diagnostic ---")
print("Total callbacks:", callback_count)
print("Total frames:", total_frames)
print("Expected frames:", SAMPLE_RATE * 10)
