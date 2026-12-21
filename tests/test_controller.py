import threading
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from parallax.core.state import OperationMode
from parallax.vision.controller import VisionController


def _make_config():
    return SimpleNamespace(
        CAMERA_ID=0,
        FRAME_WIDTH=640,
        FRAME_HEIGHT=480,
        DRAW_LANDMARKS=False,
        CLICK_COOLDOWN=0.0,
        FIST_TOGGLE_SECONDS=1.0,
    )


def _make_controller(actions=None, state=None, config=None):
    tracker = MagicMock()
    tracker.process.return_value = None
    classifier = MagicMock()
    actions = actions or MagicMock()
    actions.screen_size.return_value = (1920, 1080)
    state = state or OperationMode("vision")
    config = config or _make_config()
    return VisionController(tracker, classifier, actions, state, config), actions, state


def test_apply_gesture_dispatches_action():
    controller, actions, _ = _make_controller()
    frame = object()
    landmarks = [SimpleNamespace(x=0.5, y=0.5, z=0.0)] * 21

    controller._apply_gesture(frame, "LEFT_CLICK", landmarks)

    assert actions.method_calls, f"Expected an action call on LEFT_CLICK, got: {actions.mock_calls}"


def test_controller_run_stops_cleanly_on_event():
    controller, _, _ = _make_controller()
    stop_event = threading.Event()
    stop_event.set()

    fake_cap = MagicMock()
    fake_cap.isOpened.return_value = True

    with patch("cv2.VideoCapture", return_value=fake_cap):
        controller.run(stop_event)

    fake_cap.release.assert_called_once()