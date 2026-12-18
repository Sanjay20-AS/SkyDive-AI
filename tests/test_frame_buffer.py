
import time
from backend.perception.frame_buffer import LatestFrameBuffer


buffer = LatestFrameBuffer()

# Simulate screen producing frames quickly
for frame_number in range(1, 11):
    buffer.put(frame_number)

    print(f"Produced frame: {frame_number}")

# Simulate a slower AI model
time.sleep(1)

frame = buffer.get()

print("\nAI received frame:", frame)
print("\nBuffer statistics:", buffer.get_stats())
