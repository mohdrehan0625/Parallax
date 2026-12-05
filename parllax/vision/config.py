import os

CAMERA_ID = int(os.getenv("CAMERA_ID", "0"))
FRAME_WIDTH = int(os.getenv("FRAME_WIDTH", "1280"))
FRAME_HEIGHT = int(os.getenv("FRAME_HEIGHT", "720"))
MODEL_PATH = os.getenv("HAND_LANDMARKER_MODEL", "hand_landmarker.task")
MODEL_URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task"
TARGET_FPS = int(os.getenv("TARGET_FPS", "60"))
FAILSAFE_FPS = int(os.getenv("FAILSAFE_FPS", "15"))
PINCH_THRESHOLD = float(os.getenv("PINCH_THRESHOLD", "0.06"))
CLICK_COOLDOWN = float(os.getenv("CLICK_COOLDOWN", "0.4"))
FIST_TOGGLE_SECONDS = float(os.getenv("FIST_TOGGLE_SECONDS", "1.2"))
SCROLL_SCALE = int(os.getenv("SCROLL_SCALE", "180"))
