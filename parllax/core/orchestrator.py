import asyncio
import signal
import threading


class Orchestrator:
    def __init__(self, mode, state, actions, stop_event=None):
        self.mode = mode
        self.state = state
        self.actions = actions
        self.stop_event = stop_event or threading.Event()
        self.threads = []

    def start_vision(self):
        from ..vision import config as vision_config
        from ..vision.tracker import HandTracker
        from ..vision.gestures import GestureClassifier
        from ..vision.controller import VisionController

        tracker = HandTracker(vision_config.MODEL_PATH)
        classifier = GestureClassifier(vision_config.PINCH_THRESHOLD)
        controller = VisionController(tracker, classifier, self.actions, self.state, vision_config)
        thread = threading.Thread(target=controller.run, args=(self.stop_event,), name="parallax-vision", daemon=True)
        thread.start()
        self.threads.append(thread)

    def start_voice(self):
        from ..assistant.config import AssistantConfig
        from ..assistant.providers import LLMProvider
        from ..assistant.tools import AssistantTools
        from ..assistant.pipeline import AssistantPipeline

        config = AssistantConfig()
        provider = LLMProvider(config)
        tools = AssistantTools(self.actions, self.state)
        pipeline = AssistantPipeline(config, provider, tools, self.state)

        def voice_worker():
            asyncio.run(pipeline.run(self.stop_event))

        thread = threading.Thread(target=voice_worker, name="parallax-voice", daemon=True)
        thread.start()
        self.threads.append(thread)

    def run(self):
        print(f"[Parallax] Starting mode: {self.mode}")

        if self.mode in {"all", "vision"}:
            try:
                self.start_vision()
            except Exception as exc:
                print(f"[Vision] Could not start: {exc}")
                self.state.set_vision(False)

        if self.mode in {"all", "voice"}:
            try:
                self.start_voice()
            except Exception as exc:
                print(f"[Voice] Could not start: {exc}")

        if not self.threads:
            print("[Parallax] No enabled subsystems started.")
            return

        try:
            while any(thread.is_alive() for thread in self.threads):
                if self.stop_event.wait(0.25):
                    break
        except KeyboardInterrupt:
            print("[Parallax] Keyboard interrupt received.")
            self.stop_event.set()
        finally:
            self.stop_event.set()
            self.actions.release_drag()
            for thread in self.threads:
                thread.join(timeout=1.0)
            print("[Parallax] Stopped.")
