
import threading
import time

from backend.perception.frame_buffer import LatestFrameBuffer


buffer = LatestFrameBuffer()

producer_done = threading.Event()

PRODUCER_FPS = 30
AI_FPS = 2
TEST_DURATION = 5

producer_elapsed = 0

def screen_producer():

    frame_interval = 1 / PRODUCER_FPS
    start_time = time.perf_counter()

    frame_number = 1

    while time.perf_counter() - start_time < TEST_DURATION:

        buffer.put(frame_number)

        frame_number += 1

        time.sleep(frame_interval)

    global producer_elapsed
    producer_elapsed = time.perf_counter() - start_time

    producer_done.set()

def ai_worker():

    last_processed_id = 0

    while True:

        result = buffer.get_latest()

        if result is not None:

            frame_id, frame = result

            if frame_id > last_processed_id:

                print(f"AI processing frame: {frame}")

                # Simulate slow AI inference
                time.sleep(1 / AI_FPS)

                buffer.mark_consumed(frame_id)

                last_processed_id = frame_id

        elif producer_done.is_set():

            break

        else:

            time.sleep(0.005)


producer_thread = threading.Thread(target=screen_producer)
ai_thread = threading.Thread(target=ai_worker)

print("Starting backpressure test...\n")

start_time = time.perf_counter()

producer_thread.start()
ai_thread.start()

producer_thread.join()
ai_thread.join()

elapsed = time.perf_counter() - start_time

stats = buffer.get_stats()

print("\n--- Backpressure Benchmark ---")
print(f"Total duration: {elapsed:.2f} seconds")
print(f"Producer duration: {producer_elapsed:.2f} seconds")
print(f"Producer FPS: {stats['frames_received'] / producer_elapsed:.2f}")
print(f"AI processing FPS: {stats['frames_consumed'] / elapsed:.2f}")
print(f"Frames received: {stats['frames_received']}")
print(f"Frames processed: {stats['frames_consumed']}")
print(f"Frames overwritten: {stats['frames_overwritten']}")