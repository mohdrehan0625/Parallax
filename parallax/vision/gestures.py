import math
import time


class GestureClassifier:
    def __init__(self, pinch_threshold: float = 0.06):
        self.pinch_threshold = pinch_threshold
        self.prev_wrist = None

    @staticmethod
    def _distance(a, b):
        return math.hypot(a.x - b.x, a.y - b.y)

    def classify(self, landmarks):
        if not landmarks:
            return "IDLE", {}

        thumb = landmarks[4]
        index = landmarks[8]
        middle = landmarks[12]
        ring = landmarks[16]
        pinky = landmarks[20]

        index_up = index.y < landmarks[6].y
        middle_up = middle.y < landmarks[10].y
        ring_up = ring.y < landmarks[14].y
        pinky_up = pinky.y < landmarks[18].y

        thumb_index = self._distance(thumb, index)
        thumb_middle = self._distance(thumb, middle)

        if thumb_index < self.pinch_threshold:
            return "LEFT_CLICK", {"distance": thumb_index}
        if thumb_middle < self.pinch_threshold:
            return "RIGHT_CLICK", {"distance": thumb_middle}
        if index_up and middle_up and not ring_up and not pinky_up:
            return "SCROLL", {}
        if not index_up and not middle_up and not ring_up and not pinky_up:
            return "FIST", {}
        if index_up and middle_up and ring_up and pinky_up:
            return "MOVE", {}
        if index_up:
            return "MOVE", {}
        return "IDLE", {}
