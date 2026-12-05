# Parallax Implementation Plan

## Goal

Build `Parallax` as a clean desktop assistant that combines MediaPipe/OpenCV hand control with a voice/LLM pipeline while preserving the two reference repositories unchanged.

## Target file structure

```text
Parallax/
├── main.py                         # CLI entry point
├── IMPLEMENTATION_PLAN.md          # This artifact
├── .env.example                    # Public environment variable template
├── .gitignore
├── requirements.txt                # Consolidated, Windows-friendly dependencies
├── README.md
├── parallax/
│   ├── __init__.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── actions.py              # OS abstraction and safety lock
│   │   ├── state.py                # Shared mode/wake state
│   │   └── orchestrator.py         # Concurrent camera and voice loops
│   ├── vision/
│   │   ├── __init__.py
│   │   ├── config.py
│   │   ├── tracker.py
│   │   ├── gestures.py
│   │   └── controller.py
│   └── assistant/
│       ├── __init__.py
│       ├── config.py
│       ├── providers.py            # LLM provider adapters
│       ├── tools.py                # OS tool bridge through actions.py
│       └── pipeline.py             # Speech input, wake word, LLM, TTS
└── tests/
    ├── test_actions.py
    └── test_gestures.py
```

## Dependency strategy

- Python 3.11 or 3.12 is recommended for MediaPipe and LiveKit compatibility.
- Core runtime: `opencv-python`, `mediapipe`, `numpy`, `pyautogui`, `python-dotenv`.
- Voice runtime: `SpeechRecognition`, `pyttsx3`, `PyAudio`, `openai`, `google-generativeai`, `requests`.
- Optional LiveKit packages remain documented but are not required for the local voice fallback.
- `PyAudio` is included for local microphone support and may require a matching wheel on Windows.
- No API key or secret is stored in source; credentials are read only from `.env`.

## Threading and async model

- `main.py` parses `--mode all|vision|voice` and constructs the orchestrator.
- The orchestrator owns an `OperationMode` state object guarded by `threading.RLock`.
- Vision runs in a dedicated non-daemon camera thread:
  - OpenCV camera acquisition
  - MediaPipe task model inference
  - gesture classification and cursor intent generation
  - all OS calls delegated to `actions.py`
- Voice runs in a dedicated non-daemon worker thread with its own `asyncio` event loop:
  - microphone and wake-word handling
  - provider calls
  - voice command parsing
  - TTS output
- Blocking OS and network operations never execute inside the MediaPipe frame loop.
- Camera and voice loops stop by shared cancellation events. OpenCV windows are released and cursor drag is dropped on shutdown.

## Shared mode/wake toggle

- `all`: vision and voice are enabled.
- `vision`: only vision loop runs.
- `voice`: only voice loop runs.
- Voice commands include `vision on/off`, `voice on/off`, `pause parallax`, and `resume parallax`.
- A held fist gesture acts as the vision pause/resume toggle; a cooldown prevents repeated toggles.
- When vision is disabled, gesture actions are discarded while the camera preview remains available.
- Voice and vision state changes are serialized through `OperationMode` and `ActionLayer` so one modality cannot emit overlapping cursor operations.

## OS action abstraction

`ActionLayer` is the only module permitted to import `pyautogui` or execute OS process/window/file operations.
- Thread-safe cursor move, left/right click, scroll, mouse-down/up, and relative movement.
- Open URL, open file/folder, open application, move/rename file, and focus-window helpers.
- Application and file operations use allow-listed, configurable launch behavior and never shell=True.
- Drag state is fail-safe: hand loss or shutdown always releases the mouse button.
- PyAutoGUI failsafe is configurable and no control action is emitted while the global vision gate is closed.

## Vision pipeline

- Port the stable MediaPipe tracking concepts from the working reference implementations.
- Use normalized landmarks, relative cursor movement, an EMA/low-pass cursor filter, click/scroll cooldowns, drag state, and a safety FPS gate.
- Gestures:
  - open palm = move
  - thumb/index pinch = left click
  - thumb/middle pinch = right click
  - peace sign = scroll
  - held fist = drag or mode toggle depending on hold duration
- A human-visible OpenCV preview reports mode and active gesture.

## Voice/LLM pipeline

- Environment-loaded configuration with a local console and microphone fallback.
- Wake phrase: configurable (`PARALLAX_WAKE_WORD`, default `parallax`).
- Speech recognition is performed locally through an available recognizer/provider and no key is printed or logged.
- OpenAI or Google provider adapters, selected by `LLM_PROVIDER`.
- Built-in command parser handles `open`, `search`, `click`, `right click`, `scroll`, `move`, and mode commands.
- Unknown requests are sent to the configured LLM; tool/OS requests are routed through `ActionLayer`.
- Graceful degraded mode prints a clear error if microphone or API credentials are unavailable.

## Validation

- Unit tests mock the OS action layer and validate gesture classification and state transitions.
- `--mode vision` and `--mode voice` are independently executable; `--mode all` requires both local devices/services.
- Startup validates camera/model availability and reports missing credentials without crashing imports.
