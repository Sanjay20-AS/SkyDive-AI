
import threading
import time

from backend.perception.screen_capture import ScreenCapture
from backend.perception.frame_buffer import LatestFrameBuffer


TEST_DURATION = 10
AI_FPS = 2

buffer = LatestFrameBuffer()
stop_event = threading.Event()

worker_stats = {
    "processed": 0
}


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

        time.sleep(1 / AI_FPS)

        buffer.mark_consumed(frame_id)
        worker_stats["processed"] += 1


capture = ScreenCapture(
    fps=5,
    max_width=960,
    frame_buffer=buffer,
    detect_changes=False
)

worker = threading.Thread(target=ai_worker)

print("Starting real screen-to-buffer pipeline...\n")

worker.start()

capture_start = time.perf_counter()
capture.start()

try:
    time.sleep(TEST_DURATION)

finally:
    capture.stop()

capture_end = time.perf_counter()

# Allow the AI worker to finish its current frame
stop_event.set()

worker_start = capture_start
worker.join()

worker_end = time.perf_counter()

stats = buffer.get_stats()

capture_elapsed = capture_end - capture_start
total_elapsed = worker_end - capture_start

print("\n--- Screen Pipeline Benchmark ---")
print(f"Capture duration: {capture_elapsed:.2f} seconds")
print(f"Total duration: {total_elapsed:.2f} seconds")

print(
    f"Capture FPS: "
    f"{stats['frames_received'] / capture_elapsed:.2f}"
)

print(
    f"AI processing FPS: "
    f"{worker_stats['processed'] / total_elapsed:.2f}"
)

print(f"Frames received: {stats['frames_received']}")
print(f"Frames processed: {stats['frames_consumed']}")
print(f"Frames overwritten: {stats['frames_overwritten']}")
