# Parallax

Parallax is a unified multimodal desktop assistant that pairs real-time computer vision tracking with a voice and LLM interface over a shared OS control layer. Built as a standalone, environment-driven application with a single entry point, it routes vision gestures and spoken or text commands through coordinated runtime state.

## Requirements

- Windows 10/11
- Python 3.11 or 3.12
- Webcam for vision mode
- Microphone for microphone voice mode
- MediaPipe `hand_landmarker.task` model

## Setup

```powershell
cd C:\Users\user\Desktop\parallax-workspace\Parallax
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
python main.py --download-model
```

Edit `.env` to add only the credentials you intend to use. The system never prints or stores API keys in source files.

PyAudio may require a matching Windows wheel. If microphone installation fails, Parallax automatically falls back to console voice input.

## Run

```powershell
python main.py --mode all
python main.py --mode vision
python main.py --mode voice
python main.py --download-model
```

- `--mode vision`: runs the camera loop only.
- `--mode voice`: runs voice/console only.
- `--mode all`: starts both loops concurrently.
- Press `Q` or `Esc` in the vision window, or press `Ctrl+C`, to stop.

## Gestures

| Gesture | Action |
|---|---|
| Open palm | Relative cursor movement |
| Thumb/index pinch | Left click |
| Thumb/middle pinch | Right click |
| Peace sign | Scroll |
| Hold fist for 1.2 seconds | Pause/resume vision control |

While vision is paused, the camera preview remains visible but no OS actions are emitted.

## Voice commands

Wake with the configured `PARALLAX_WAKE_WORD` (default: `parallax`). Examples:

- `parallax, open notepad`
- `parallax, open https://example.com`
- `parallax, search weather today`
- `parallax, left click`
- `parallax, right click`
- `parallax, scroll down`
- `parallax, pause vision`
- `parallax, resume vision`
- `parallax, voice off`

For general requests, Parallax sends the recognized text to the configured OpenAI or Google provider.

## Architecture

```text
main.py
  -> OperationMode + ActionLayer
  -> Orchestrator
       -> camera thread: MediaPipe -> GestureClassifier -> ActionLayer
       -> voice thread: speech -> provider/tools -> ActionLayer
```

`parallax/core/actions.py` is the single OS control abstraction. It owns PyAutoGUI calls and process/file/window operations. Vision and voice code must not execute OS controls independently.

`parallax/core/state.py` holds the thread-safe runtime gates for vision and voice. `parallax/core/orchestrator.py` starts them concurrently and shares a cancellation event.

## Safety

- PyAutoGUI corner failsafe is enabled unless `--no-desktop-failsafe` is passed.
- Cursor and click operations stop when vision mode is paused.
- The fist mode toggle has a cooldown.
- Mouse drag state is released during shutdown and hand-loss handling.
- Application opening uses a small allowlist for common Windows applications; unknown names are resolved with `PATH` only.

## Configuration

Copy `.env.example` to `.env`. Important variables:

| Variable | Purpose |
|---|---|
| `LLM_PROVIDER` | `openai` or `google` |
| `OPENAI_API_KEY` | OpenAI provider key |
| `GOOGLE_API_KEY` | Google provider key |
| `PARALLAX_WAKE_WORD` | Spoken wake phrase |
| `CAMERA_ID` | OpenCV camera index |
| `HAND_LANDMARKER_MODEL` | MediaPipe model path |

Optional LiveKit credentials are preserved for future LiveKit integration but are not required by the local voice pipeline.

## Notes

Parallax runs from a single entry point (`main.py`) with a lightweight, environment-based local pipeline rather than a browser setup flow, keeping real-time vision, voice/LLM tooling, and desktop actions cleanly decoupled. Optional LiveKit variables remain available for future integration without affecting local voice or console execution.

## Verification & Benchmarks

Headless unit, fixture, controller-mock, and benchmark suite (Python 3.11.9, Windows, `pytest 9.2.0`, `pytest-benchmark 5.3.1`):

- Run: `New-Item -ItemType Directory -Force artifacts | Out-Null` then `.venv\Scripts\python -m pytest -v -m "not hardware" --benchmark-json=artifacts/benchmark.json`
- CI workflow: `.github/workflows/ci.yml` runs headless checks with `-m "not hardware"`.

```
|                Benchmark            |   Min   | Median  |   Mean  |   Throughput   |
|                  ---                |   ---   |   ---   |   ---   |     ---        |
| `test_benchmark_state_toggle`       | 0.48 us | 0.74 us | 0.78 us | 1,288.0 Kops/s |
| `test_benchmark_classify_pinch`     | 1.50 us | 2.30 us | 2.54 us | 393.5 Kops/s   |
| `test_benchmark_classify_open_palm` | 1.80 us | 2.60 us | 2.65 us | 377.2 Kops/s   |
```

Tests requiring a physical camera, microphone, or external model assets use the `hardware` marker (`-m "not hardware"` skips them in CI).