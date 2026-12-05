import argparse
import os
import threading
from dotenv import load_dotenv

from parallax.core.actions import ActionLayer
from parallax.core.orchestrator import Orchestrator
from parallax.core.state import OperationMode


def download_model(destination: str) -> None:
    if os.path.exists(destination):
        print(f"Model already exists: {destination}")
        return
    try:
        from urllib.request import urlretrieve
        from parallax.vision.config import MODEL_URL
        print(f"Downloading MediaPipe hand model to {destination}...")
        urlretrieve(MODEL_URL, destination)
        print("Model download complete.")
    except Exception as exc:
        raise RuntimeError(f"Could not download model: {exc}")


def parse_args():
    parser = argparse.ArgumentParser(description="Parallax multimodal desktop assistant")
    parser.add_argument("--mode", choices=["all", "vision", "voice"], default="all")
    parser.add_argument("--download-model", action="store_true", help="Download the MediaPipe hand landmarker model")
    parser.add_argument("--no-desktop-failsafe", action="store_true", help="Disable PyAutoGUI corner failsafe")
    return parser.parse_args()


def main():
    load_dotenv()
    args = parse_args()

    if args.download_model:
        from parallax.vision.config import MODEL_PATH
        download_model(MODEL_PATH)

    state = OperationMode(args.mode)
    actions = ActionLayer(failsafe=not args.no_desktop_failsafe)
    orchestrator = Orchestrator(args.mode, state, actions, threading.Event())
    orchestrator.run()


if __name__ == "__main__":
    main()
