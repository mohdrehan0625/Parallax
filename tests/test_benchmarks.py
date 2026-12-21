import json
from dataclasses import dataclass
from pathlib import Path

from parallax.core.state import OperationMode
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

PINCH_LANDMARKS = [
    Landmark(x=row[0], y=row[1], z=row[2] if len(row) > 2 else 0.0)
    for row in FIXTURES["pinch"]
]
PALM_LANDMARKS = [
    Landmark(x=row[0], y=row[1], z=row[2] if len(row) > 2 else 0.0)
    for row in FIXTURES["open_palm"]
]


def test_benchmark_classify_pinch(benchmark):
    classifier = GestureClassifier()
    result = benchmark(classifier.classify, PINCH_LANDMARKS)
    assert isinstance(result, tuple)


def test_benchmark_classify_open_palm(benchmark):
    classifier = GestureClassifier()
    result = benchmark(classifier.classify, PALM_LANDMARKS)
    assert isinstance(result, tuple)


def test_benchmark_state_toggle(benchmark):
    state = OperationMode("all")
    benchmark(state.toggle_vision)