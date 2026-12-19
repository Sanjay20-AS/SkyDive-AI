import sounddevice as sd
from scipy.io.wavfile import write
from pathlib import Path

SAMPLE_RATE = 16000
DURATION = 15
DEVICE_ID = 1

print("Recording started. Speak something...")

audio = sd.rec(
    int(DURATION * SAMPLE_RATE),
    samplerate=SAMPLE_RATE,
    channels=1,
    dtype="int16",
    device=DEVICE_ID
)

sd.wait()

output_dir = Path("recordings")
output_dir.mkdir(exist_ok=True)

output_file = output_dir / "mic_test.wav"
write(output_file, SAMPLE_RATE, audio)

print(f"Recording saved: {output_file}")