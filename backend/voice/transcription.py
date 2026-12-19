
import threading
import queue
import numpy as np
import time

from faster_whisper import WhisperModel
from backend.voice.transcript_merger import TranscriptMerger


class TranscriptionWorker:

    def __init__(self, audio_queue, model_size="tiny"):

        self.audio_queue = audio_queue

        print("Loading Faster-Whisper model...")

        self.model = WhisperModel(
            model_size,
            device="cpu",
            compute_type="int8"
        )

        print("Faster-Whisper model loaded.")

        self.running = False
        self.worker_thread = None

        self.transcriptions = []
        self.merger = TranscriptMerger()

        self.segment_results = []

    def process_audio(self):

        while self.running or not self.audio_queue.empty():

            try:
                item = self.audio_queue.get(timeout=0.2)

            except queue.Empty:
                continue

            try:
                # Extract audio and its global starting time
                audio_chunk = item["audio"]
                chunk_start_time = item["start_time"]

                audio_float = (
                    audio_chunk.flatten().astype(np.float32) / 32768.0
                )

                start_time = time.time()

                segments, info = self.model.transcribe(
                    audio_float,
                    language="en",
                    beam_size=1,
                    vad_filter=False,
                    condition_on_previous_text=False,
                    word_timestamps=True
                )

                recognized_text = ""
                chunk_segments = []

                for segment in segments:

                    global_start = (
                        chunk_start_time + segment.start
                    )

                    global_end = (
                        chunk_start_time + segment.end
                    )

                    chunk_segments.append({
                        "text": segment.text.strip(),
                        "start": global_start,
                        "end": global_end
                    })

                recognized_text = " ".join(
                    segment["text"]
                    for segment in chunk_segments
                ).strip()

                if recognized_text:

                    self.transcriptions.append(recognized_text)

                    self.segment_results.extend(chunk_segments)
                    print("\n--- Segment Timestamp Details ---")

                    for segment in chunk_segments:
                        print(
                            f"{segment['start']:.2f}s - "
                            f"{segment['end']:.2f}s: "
                            f"{segment['text']}"
                        )
                    merged_text = self.merger.add_segments(
                        chunk_segments
                    )

                    processing_time = time.time() - start_time

                    print("\nRecognized speech:", recognized_text)

                    print(
                        f"Chunk start time: {chunk_start_time:.2f}s"
                    )

                    print(
                        f"Transcription processing time: "
                        f"{processing_time:.2f} seconds"
                    )

                    print("Merged transcript:", merged_text)

            except Exception as error:
                print("Transcription error:", error)

            finally:
                self.audio_queue.task_done()

    def start(self):

        if self.running:
            return

        self.running = True

        self.worker_thread = threading.Thread(
            target=self.process_audio,
            daemon=True
        )

        self.worker_thread.start()

    def stop(self):

        self.running = False

        if self.worker_thread:
            self.worker_thread.join()

    def get_transcriptions(self):
        return self.transcriptions

    def get_final_transcript(self):
        return self.merger.get_transcript()

    def get_segments(self):
        return self.segment_results
