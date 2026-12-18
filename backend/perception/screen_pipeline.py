
import threading
import time

from backend.perception.screen_capture import ScreenCapture
from backend.perception.frame_buffer import LatestFrameBuffer


TEST_DURATION = 10
AI_FPS = 2

buffer = LatestFrameBuffer()
stop_event = threading.Event()


def ai_worker():

    while True:

        result = buffer.get_latest()

        if result is None:

            if stop_event.is_set():
                break

            time.sleep(0.01)
            continue

        frame_id, frame = result

        height, width = frame.shape[:2]

        print(
            f"AI processing frame {frame_id} "
            f"| Resolution: {width}x{height}"
        )

        # Simulate AI inference
        time.sleep(1 / AI_FPS)

        buffer.mark_consumed(frame_id)


capture = ScreenCapture(
    fps=5,
    frame_buffer=buffer
)

worker = threading.Thread(target=ai_worker)

print("Starting real screen-to-buffer pipeline...\n")

start_time = time.perf_counter()

worker.start()
capture.start()

try:
    time.sleep(TEST_DURATION)

finally:
    capture.stop()
    stop_event.set()
    worker.join()

elapsed = time.perf_counter() - start_time

stats = buffer.get_stats()

print("\n--- Screen Pipeline Benchmark ---")
print(f"Total duration: {elapsed:.2f} seconds")
print(f"Frames received: {stats['frames_received']}")
print(f"Frames processed: {stats['frames_consumed']}")
print(f"Frames overwritten: {stats['frames_overwritten']}")
print(
    f"Capture FPS: "
    f"{stats['frames_received'] / elapsed:.2f}"
)
print(
    f"AI processing FPS: "
    f"{stats['frames_consumed'] / elapsed:.2f}"
)
