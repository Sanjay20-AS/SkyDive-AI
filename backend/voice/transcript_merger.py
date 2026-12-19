
import re


class TranscriptMerger:

    def __init__(self):
        self.segments = []

    def normalize(self, text):
        return re.sub(
            r"[^\w']",
            "",
            text.lower()
        ).strip()

    def remove_overlap(self, existing_text, new_text):

        existing_words = existing_text.split()
        new_words = new_text.split()

        max_overlap = min(
            len(existing_words),
            len(new_words)
        )

        overlap_count = 0

        # Find the largest matching word sequence
        for size in range(1, max_overlap + 1):

            existing_part = [
                self.normalize(word)
                for word in existing_words[-size:]
            ]

            new_part = [
                self.normalize(word)
                for word in new_words[:size]
            ]

            if existing_part == new_part:
                overlap_count = size

        # Remove repeated words from the new text
        remaining_words = new_words[overlap_count:]

        return " ".join(remaining_words), overlap_count

    def add_segments(self, new_segments):

        added_count = 0
        duplicate_count = 0

        for new_segment in new_segments:

            new_text = new_segment["text"].strip()

            if not new_text:
                continue

            new_start = new_segment["start"]
            new_end = new_segment["end"]

            # Check for an exact duplicate with overlapping timestamps
            is_duplicate = False

            for existing in self.segments:

                overlap_start = max(
                    new_start,
                    existing["start"]
                )

                overlap_end = min(
                    new_end,
                    existing["end"]
                )

                time_overlap = max(
                    0,
                    overlap_end - overlap_start
                )

                if (
                    self.normalize(new_text)
                    == self.normalize(existing["text"])
                    and time_overlap > 0
                ):
                    is_duplicate = True
                    duplicate_count += 1
                    break

            if is_duplicate:
                continue

            # Remove partial word overlap with the previous segment
            if self.segments:

                previous_text = self.segments[-1]["text"]

                cleaned_text, overlap_count = self.remove_overlap(
                    previous_text,
                    new_text
                )

                if overlap_count > 0:
                    duplicate_count += overlap_count

                new_text = cleaned_text

            if not new_text.strip():
                continue

            self.segments.append({
                "text": new_text,
                "start": new_start,
                "end": new_end
            })

            added_count += 1

        self.segments.sort(
            key=lambda segment: segment["start"]
        )

        print(
            f"Segments added: {added_count}, "
            f"duplicate words removed: {duplicate_count}"
        )

        return self.get_transcript()

    def get_transcript(self):

        return " ".join(
            segment["text"]
            for segment in self.segments
        )

    def get_segments(self):
        return self.segments
