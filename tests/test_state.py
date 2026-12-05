from parallax.core.state import OperationMode


def test_vision_mode_toggle():
    state = OperationMode("all")
    assert state.vision_enabled()
    assert state.toggle_vision() is False
    assert not state.vision_enabled()


def test_voice_only_defaults():
    state = OperationMode("voice")
    assert state.voice_enabled()
    assert not state.vision_enabled()
