
import cv2
import mss
import numpy as np
import threading
import time


class ScreenCapture:

    def __init__(
    self,
    fps=5,
    max_width=1280,
    frame_buffer=None,
    detect_changes=True
):
        self.fps = fps
        self.max_width = max_width
        self.frame_buffer = frame_buffer
        self.detect_changes = detect_changes

        # Frame storage
        self.latest_frame = None
        self.previous_frame = None

        # Thread management
        self.running = False
        self.lock = threading.Lock()
        self.capture_thread = None

        # Performance statistics
        self.captured_frames = 0
        self.changed_frames = 0

    
    def capture_loop(self):

        frame_interval = 1 / self.fps

        with mss.MSS() as screen:

            monitor = screen.monitors[1]

            while self.running:

                start_time = time.perf_counter()

                screenshot = screen.grab(monitor)

                frame = np.array(screenshot)

                # Convert BGRA to BGR
                frame = cv2.cvtColor(
                    frame,
                    cv2.COLOR_BGRA2BGR
                )

                # Resize frame to reduce processing load
                height, width = frame.shape[:2]

                if width > self.max_width:
                    new_height = int(
                        height * self.max_width / width
                    )

                    frame = cv2.resize(
                        frame,
                        (self.max_width, new_height)
                    )

                # Detect visual changes only when enabled
                changed = False

                if self.detect_changes and self.previous_frame is not None:

                    difference = cv2.absdiff(
                        frame,
                        self.previous_frame
                    )

                    change_score = np.mean(difference)

                    changed = change_score > 2.0

                with self.lock:

                    self.latest_frame = frame.copy()

                    if changed:
                        self.changed_frames += 1

                    if self.detect_changes:
                        self.previous_frame = frame.copy()

                    self.captured_frames += 1

                # Send latest frame to the buffer
                if self.frame_buffer is not None:
                    self.frame_buffer.put(frame.copy())

                elapsed = time.perf_counter() - start_time

                time.sleep(
                    max(0, frame_interval - elapsed)
                )

    def start(self):

        if self.running:
            return

        self.running = True

        self.capture_thread = threading.Thread(
            target=self.capture_loop,
            daemon=True
        )

        self.capture_thread.start()

        print("Screen Capture Started")

    def get_latest_frame(self):

        with self.lock:

            if self.latest_frame is None:
                return None

            return self.latest_frame.copy()

    def stop(self):

        self.running = False

        if self.capture_thread:
            self.capture_thread.join(timeout=2)

        print("Screen Capture Stopped")

    def get_stats(self):

        with self.lock:

            return {
                "captured_frames": self.captured_frames,
                "changed_frames": self.changed_frames,
                "target_fps": self.fps
            }


if __name__ == "__main__":

    capture = ScreenCapture(fps=5)

    capture.start()

    try:

        while True:

            frame = capture.get_latest_frame()

            if frame is not None:

                cv2.imshow(
                    "SkyDive AI - Screen Capture",
                    frame
                )

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    except KeyboardInterrupt:
        pass

    finally:

        capture.stop()
        cv2.destroyAllWindows()

