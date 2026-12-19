
import sounddevice as sd
import queue
import threading
import numpy as np
import time


class AudioCapture:

    def __init__(
        self,
        sample_rate=16000,
        chunk_duration=5,
        device_id=1,
        overlap_duration=1
    ):
        self.sample_rate = sample_rate
        self.chunk_duration = chunk_duration
        self.device_id = device_id
        self.overlap_duration = overlap_duration

        self.chunk_size = int(
            sample_rate * chunk_duration
        )

        self.overlap_samples = int(
            sample_rate * overlap_duration
        )

        self.step_size = (
            self.chunk_size - self.overlap_samples
        )

        if self.step_size <= 0:
            raise ValueError(
                "Overlap must be shorter than chunk duration."
            )

        self.audio_queue = queue.Queue(maxsize=15)

        self.running = False
        self.capture_thread = None

        self.audio_parts = []
        self.audio_samples = 0

        # Track positions in the original recording
        self.total_samples_captured = 0
        self.next_chunk_start = 0

        self.chunks_captured = 0
        self.chunks_dropped = 0

    def audio_callback(self, indata, frames, time_info, status):

        if status:
            print("Audio status:", status)

        # Store incoming audio only once
        self.audio_parts.append(indata.copy())
        self.audio_samples += frames
        self.total_samples_captured += frames

        while self.audio_samples >= self.chunk_size:

            combined_audio = np.concatenate(
                self.audio_parts,
                axis=0
            )

            # Extract a complete audio window
            audio_chunk = combined_audio[:self.chunk_size]

            # Calculate the chunk's position in the recording
            chunk_start_time = (
                self.next_chunk_start / self.sample_rate
            )

            try:
                self.audio_queue.put_nowait({
                    "audio": audio_chunk,
                    "start_time": chunk_start_time
                })

                self.chunks_captured += 1

            except queue.Full:
                self.chunks_dropped += 1

            # Advance by 4 seconds and retain 1 second
            remaining_audio = combined_audio[self.step_size:]

            self.audio_parts = (
                [remaining_audio]
                if len(remaining_audio) > 0
                else []
            )

            self.audio_samples = len(remaining_audio)

            # Update the next window's starting position
            self.next_chunk_start += self.step_size

    def capture_loop(self):

        print("Microphone capture started.")

        try:
            with sd.InputStream(
                samplerate=self.sample_rate,
                channels=1,
                dtype="int16",
                blocksize=1024,
                device=self.device_id,
                callback=self.audio_callback
            ):
                while self.running:
                    time.sleep(0.1)

        except Exception as error:
            print("Microphone capture error:", error)
            self.running = False

        print("Microphone capture stopped.")

    def start(self):

        if self.running:
            return

        self.running = True

        self.capture_thread = threading.Thread(
            target=self.capture_loop,
            daemon=True
        )

        self.capture_thread.start()

    def stop(self):

        self.running = False

        if self.capture_thread:
            self.capture_thread.join()

        # Process any remaining audio after capture stops
        if self.audio_samples > 0:

            combined_audio = np.concatenate(
                self.audio_parts,
                axis=0
            )

            chunk_start_time = (
                self.next_chunk_start / self.sample_rate
            )

            try:
                self.audio_queue.put({
                    "audio": combined_audio,
                    "start_time": chunk_start_time
                })

                self.chunks_captured += 1

            except queue.Full:
                self.chunks_dropped += 1

            self.audio_parts = []
            self.audio_samples = 0

    def get_stats(self):

        return {
            "chunks_captured": self.chunks_captured,
            "chunks_dropped": self.chunks_dropped,
            "chunks_waiting": self.audio_queue.qsize()
        }
