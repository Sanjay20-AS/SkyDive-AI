# SkyDive AI

**A real-time AI computer assistant that observes the screen, listens to voice instructions, and aims to help users interact with their computers.**

SkyDive AI is an experimental desktop AI agent project focused on combining real-time screen capture, voice input, speech transcription, and intelligent decision-making.

The goal is to build an assistant that can understand what is happening on the screen, interpret natural-language instructions, and eventually perform appropriate computer actions safely.

## Current Features

### 1. Screen Capture
- Captures the desktop screen using Python.
- Supports configurable capture FPS.
- Resizes frames to reduce processing overhead.
- Detects screen changes to avoid unnecessary frame processing.
- Maintains the latest captured frame.

### 2. Frame Buffer and Backpressure Handling
- Implements a latest-frame-wins buffer.
- Prevents the system from accumulating an unlimited queue of outdated frames.
- Tracks received, consumed, and overwritten frames.
- Helps manage situations where AI processing is slower than screen capture.

### 3. Voice Input
- Captures microphone audio using `sounddevice`.
- Processes audio in chunks.
- Uses overlapping audio windows to reduce interruptions between chunks.
- Tracks audio chunk timestamps.
- Uses a bounded queue to manage incoming audio.

### 4. Speech Transcription
- Uses Faster-Whisper for speech-to-text conversion.
- Runs the Tiny model on CPU with INT8 computation.
- Processes audio chunks in a background worker.
- Maintains transcription results and segment timestamps.

### 5. Transcript Merging
- Combines transcription segments.
- Uses timestamps and word-overlap matching to reduce repeated words caused by overlapping audio chunks.

## Technology Stack

- **Language:** Python
- **Screen Capture:** OpenCV, MSS
- **Audio Capture:** SoundDevice, NumPy
- **Speech Recognition:** Faster-Whisper
- **Concurrency:** Python threading and queues

## Project Structure

```text
SkyDive-AI/
│
├── backend/
│   ├── core/
│   ├── execution/
│   ├── inference/
│   │
│   ├── perception/
│   │   ├── screen_capture.py
│   │   ├── frame_buffer.py
│   │   └── screen_pipeline.py
│   │
│   ├── voice/
│   │   ├── audio_capture.py
│   │   ├── transcription.py
│   │   └── transcript_merger.py
│   │
│   └── main.py
│
├── tests/
│   ├── benchmark_capture.py
│   ├── test_backpressure.py
│   ├── test_frame_buffer.py
│   ├── test_screen_pipeline.py
│   ├── test_audio_capture.py
│   ├── test_continuous_transcription.py
│   ├── test_microphone.py
│   ├── test_microphone_stream.py
│   ├── test_stream_file_transcription.py
│   ├── test_transcript_merger.py
│   └── test_transcription.py
│
├── recordings/
├── screenshots/
├── requirements.txt
└── .gitignore
```

*Note: The structure represents the current development layout; some directories are reserved for future components.*

## Getting Started

### Prerequisites

- Python 3.10 or later
- A working microphone
- Windows, Linux, or macOS (platform-specific capture configuration may be required)

### Installation

Clone the repository:

```bash
git clone https://github.com/Sanjay20-AS/SkyDive-AI.git
cd SkyDive-AI
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### Running Tests

Run individual components using Python module execution.

For example:

```bash
python -m tests.test_screen_pipeline
```

```bash
python -m tests.test_microphone_stream
```

```bash
python -m tests.test_continuous_transcription
```

Some tests require microphone access and a configured audio input device.

## Development Progress

| Component | Status |
|---|---|
| Screen capture | Implemented |
| Screen change detection | Implemented |
| Latest-frame buffer | Implemented |
| Backpressure handling | Prototype tested |
| Microphone capture | Implemented |
| Audio chunking and overlap | Implemented |
| Faster-Whisper transcription | Implemented |
| Transcript merging | Basic implementation |
| Screen understanding | Planned |
| AI decision engine | Planned |
| Safe computer action execution | Planned |
| End-to-end agent integration | Planned |

## Current Limitations

- Speech recognition accuracy can vary depending on microphone quality and background noise.
- The Tiny Whisper model is selected to keep CPU and memory requirements manageable.
- Transcript merging is still a basic implementation.
- Screen capture is implemented, but the system does not yet understand screen contents.
- Computer actions are not yet implemented.

## Roadmap

1. Build screen understanding.
2. Develop the AI decision-making component.
3. Connect screen observations with voice instructions.
4. Implement controlled and safe computer actions.
5. Integrate the components into a complete agent workflow.
6. Benchmark performance and improve reliability.

## Project Goal

The long-term goal of SkyDive AI is to create a responsive desktop assistant that can observe, understand, and interact with a computer through natural-language instructions.

**Status:** Active development 🚧
