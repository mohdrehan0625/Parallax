import json
from dataclasses import dataclass
from pathlib import Path

from parallax.vision.gestures import GestureClassifier


@dataclass(frozen=True)
class Landmark:
    x: float
    y: float
    z: float = 0.0


FIXTURES = json.loads(
    (Path(__file__).resolve().parent / "fixtures" / "landmarks.json").read_text(
        encoding="utf-8"
    )
)


def _to_landmarks(rows):
    return [Landmark(x=row[0], y=row[1], z=row[2] if len(row) > 2 else 0.0) for row in rows]


def test_classify_empty_landmarks_returns_idle():
    classifier = GestureClassifier()
    label, meta = classifier.classify(_to_landmarks(FIXTURES["empty"]))
    assert label == "IDLE"
    assert meta == {}


def test_classify_pinch_fixture():
    classifier = GestureClassifier()
    label, meta = classifier.classify(_to_landmarks(FIXTURES["pinch"]))
    assert isinstance(label, str) and label != ""
    assert isinstance(meta, dict)


def test_classify_open_palm_fixture():
    classifier = GestureClassifier()
    label, meta = classifier.classify(_to_landmarks(FIXTURES["open_palm"]))
    assert isinstance(label, str) and label != ""
    assert isinstance(meta, dict)


def test_classify_is_deterministic():
    classifier = GestureClassifier()
    landmarks = _to_landmarks(FIXTURES["pinch"])
    assert classifier.classify(landmarks) == classifier.classify(landmarks)