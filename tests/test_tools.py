from parallax.assistant.tools import AssistantTools
from parallax.core.state import OperationMode


class FakeActions:
    def __init__(self):
        self.click_count = 0

    def click(self, button):
        self.click_count += 1


def test_voice_toggle_command():
    state = OperationMode("all")
    actions = FakeActions()
    tools = AssistantTools(actions, state)
    reply = tools.handle("pause parallax")
    assert reply == "Vision control paused."
    assert not state.vision_enabled()


def test_click_command():
    state = OperationMode("all")
    actions = FakeActions()
    tools = AssistantTools(actions, state)
    assert tools.handle("left click") == "Clicked."
    assert actions.click_count == 1
