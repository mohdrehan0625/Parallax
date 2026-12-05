import re
import webbrowser
from urllib.parse import quote


class AssistantTools:
    def __init__(self, actions, state):
        self.actions = actions
        self.state = state

    def handle(self, text: str):
        command = text.strip().lower()

        if "pause parallax" in command or "stop vision" in command:
            self.state.set_vision(False)
            return "Vision control paused."
        if "resume parallax" in command or "start vision" in command:
            self.state.set_vision(True)
            return "Vision control resumed."
        if "voice off" in command or "mute voice" in command:
            self.state.set_voice(False)
            return "Voice loop disabled."
        if "voice on" in command or "unmute voice" in command:
            self.state.set_voice(True)
            return "Voice loop enabled."

        if command.startswith("open "):
            target = text.strip()[5:].strip()
            if re.match(r"^https?://", target, re.I) or target.startswith("www."):
                self.actions.open_url(target)
                return f"Opening {target}."
            return f"Opening {self.actions.open_app(target)}."

        if command.startswith("search "):
            query = text.strip()[7:].strip()
            url = "https://www.google.com/search?q=" + quote(query)
            self.actions.open_url(url)
            return f"Searching for {query}."

        if command in {"left click", "click"}:
            self.actions.click("left")
            return "Clicked."
        if "right click" in command:
            self.actions.right_click()
            return "Right clicked."
        if "scroll up" in command:
            self.actions.scroll(400)
            return "Scrolled up."
        if "scroll down" in command:
            self.actions.scroll(-400)
            return "Scrolled down."

        return None
