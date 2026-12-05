import os
import time
from pathlib import Path


class HandTracker:
    def __init__(self, model_path: str):
        try:
            import cv2
            import mediapipe as mp
            from mediapipe.tasks import python
            from mediapipe.tasks.python import vision
        except Exception as exc:
            raise RuntimeError(f"Vision dependencies unavailable: {exc}")

        path = Path(model_path)
        if not path.exists():
            raise FileNotFoundError(
                f"MediaPipe model missing at {path}. Set HAND_LANDMARKER_MODEL or download hand_landmarker.task."
            )

        base_options = python.BaseOptions(model_asset_path=str(path.resolve()))
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            num_hands=1,
            running_mode=vision.RunningMode.VIDEO,
            min_hand_detection_confidence=0.5,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        self._cv2 = cv2
        self._mp = mp
        self._vision = vision
        self.landmarker = vision.HandLandmarker.create_from_options(options)

    def process(self, bgr_frame):
        rgb = self._cv2.cvtColor(bgr_frame, self._cv2.COLOR_BGR2RGB)
        mp_image = self._mp.Image(image_format=self._mp.ImageFormat.SRGB, data=rgb)
        timestamp_ms = int(time.monotonic() * 1000)
        return self.landmarker.detect_for_video(mp_image, timestamp_ms)

    def draw(self, frame, landmarks):
        h, w = frame.shape[:2]
        connections = [
            (0, 1), (1, 2), (2, 3), (3, 4),
            (0, 5), (5, 6), (6, 7), (7, 8),
            (5, 9), (9, 10), (10, 11), (11, 12),
            (9, 13), (13, 14), (14, 15), (15, 16),
            (13, 17), (17, 18), (18, 19), (19, 20),
            (0, 17),
        ]
        points = [(int(lm.x * w), int(lm.y * h)) for lm in landmarks]
        for start, end in connections:
            self._cv2.line(frame, points[start], points[end], (0, 255, 180), 2)
        for point in points:
            self._cv2.circle(frame, point, 4, (255, 255, 255), -1)
