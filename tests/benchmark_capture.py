
import time
from backend.perception.screen_capture import ScreenCapture


capture = ScreenCapture(fps=5)

try:
    capture.start()

    # Allow the capture engine to initialize
    time.sleep(2)

    start_stats = capture.get_stats()
    start_time = time.perf_counter()

    # Measure performance for 10 seconds
    time.sleep(10)

    end_time = time.perf_counter()
    end_stats = capture.get_stats()

    elapsed = end_time - start_time

    frames = (
        end_stats["captured_frames"]
        - start_stats["captured_frames"]
    )

    actual_fps = frames / elapsed

    print("\n--- SkyDive AI Performance Report ---")
    print(f"Measurement duration: {elapsed:.2f} seconds")
    print(f"Captured frames: {frames}")
    print(f"Target FPS: {capture.fps}")
    print(f"Actual FPS: {actual_fps:.2f}")
    print(f"Changed frames: {end_stats['changed_frames'] - start_stats['changed_frames']}")

finally:
    capture.stop()
