
import threading


class LatestFrameBuffer:

    def __init__(self):
        self.latest_frame = None
        self.latest_frame_id = 0
        self.last_delivered_id = 0

        self.lock = threading.Lock()

        self.frames_received = 0
        self.frames_consumed = 0
        self.frames_overwritten = 0

    def put(self, frame):

        with self.lock:

            # Count only frames not yet picked up by AI
            if (
                self.latest_frame is not None
                and self.latest_frame_id > self.last_delivered_id
            ):
                self.frames_overwritten += 1

            self.frames_received += 1
            self.latest_frame_id = self.frames_received
            self.latest_frame = frame

    def get_latest(self):

        with self.lock:

            if self.latest_frame is None:
                return None

            if self.latest_frame_id <= self.last_delivered_id:
                return None

            frame_id = self.latest_frame_id
            frame = self.latest_frame

            # Mark the frame as delivered to the AI
            self.last_delivered_id = frame_id

            return frame_id, frame

    def mark_consumed(self, frame_id):

        with self.lock:
            self.frames_consumed += 1

    def get_stats(self):

        with self.lock:

            return {
                "frames_received": self.frames_received,
                "frames_consumed": self.frames_consumed,
                "frames_overwritten": self.frames_overwritten
            }
