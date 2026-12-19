
from backend.voice.transcript_merger import TranscriptMerger


merger = TranscriptMerger()

test_chunks = [
    "Hello my name is Sanjay.",
    "I am studying computer science.",
    "computer science. I enjoy learning Python.",
    "I enjoy learning Python. I build AI projects."
]

print("--- Transcript Merger Test ---")

for index, chunk in enumerate(test_chunks, start=1):

    result = merger.add_chunk(chunk)

    print(f"\nChunk {index}: {chunk}")
    print(f"Merged: {result}")


print("\n--- Final Transcript ---")
print(merger.get_transcript())
