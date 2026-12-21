from types import SimpleNamespace
from parallax.vision.gestures import GestureClassifier


def lm(index, x=0.5, y=0.5):
    return SimpleNamespace(x=x, y=y)


def test_classifier_left_pinch():
    landmarks = [lm(i) for i in range(21)]
    landmarks[4] = lm(4, 0.5, 0.5)
    landmarks[8] = lm(8, 0.52, 0.5)
    gesture, _ = GestureClassifier(pinch_threshold=0.06).classify(landmarks)
    assert gesture == "LEFT_CLICK"


def test_classifier_peace_scroll():
    landmarks = [lm(i) for i in range(21)]
    landmarks[8].y = 0.2
    landmarks[6].y = 0.5
    landmarks[12].y = 0.2
    landmarks[10].y = 0.5
    landmarks[16].y = 0.8
    landmarks[14].y = 0.5
    landmarks[20].y = 0.8
    landmarks[18].y = 0.5
    gesture, _ = GestureClassifier().classify(landmarks)
    assert gesture == "SCROLL"
