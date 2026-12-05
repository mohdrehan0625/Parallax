import os
import shutil
import subprocess
import sys
import threading
import webbrowser
from pathlib import Path


class ActionError(RuntimeError):
    pass


class ActionLayer:
    """Central OS control abstraction. Vision and voice must call this class."""

    def __init__(self, failsafe: bool = True):
        self._lock = threading.RLock()
        self._drag_active = False
        try:
            import pyautogui
            pyautogui.FAILSAFE = failsafe
            pyautogui.PAUSE = 0
            self._pyautogui = pyautogui
        except Exception as exc:
            self._pyautogui = None
            self._unavailable = str(exc)

    def require_desktop(self) -> None:
        if self._pyautogui is None:
            raise ActionError(f"Desktop control unavailable: {getattr(self, '_unavailable', 'pyautogui missing')}")

    def screen_size(self):
        self.require_desktop()
        with self._lock:
            return self._pyautogui.size()

    def move(self, x: float, y: float, relative: bool = False) -> None:
        self.require_desktop()
        with self._lock:
            try:
                if relative:
                    self._pyautogui.move(int(round(x)), int(round(y)), _pause=False)
                else:
                    self._pyautogui.moveTo(int(round(x)), int(round(y)), _pause=False)
            except Exception:
                return

    def click(self, button: str = "left") -> None:
        self.require_desktop()
        with self._lock:
            button_name = "left" if button not in {"left", "middle", "right"} else button
            self._pyautogui.click(button=button_name)

    def right_click(self) -> None:
        self.click("right")

    def scroll(self, amount: int) -> None:
        self.require_desktop()
        with self._lock:
            self._pyautogui.scroll(int(amount))

    def mouse_down(self) -> None:
        self.require_desktop()
        with self._lock:
            if not self._drag_active:
                self._pyautogui.mouseDown()
                self._drag_active = True

    def mouse_up(self) -> None:
        self.require_desktop()
        with self._lock:
            if self._drag_active:
                self._pyautogui.mouseUp()
                self._drag_active = False

    def release_drag(self) -> None:
        try:
            self.mouse_up()
        except ActionError:
            pass

    def open_url(self, url: str) -> str:
        value = url.strip()
        if not (value.startswith("http://") or value.startswith("https://") or value.startswith("www.")):
            raise ActionError("Refusing to open a non-http(s) URL")
        webbrowser.open(value)
        return value

    def open_path(self, path: str) -> str:
        target = Path(path).expanduser().resolve()
        if not target.exists():
            raise ActionError(f"Path does not exist: {target}")
        if sys.platform == "win32":
            os.startfile(str(target))
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(target)], shell=False)
        else:
            subprocess.Popen(["xdg-open", str(target)], shell=False)
        return str(target)

    def open_app(self, app: str) -> str:
        value = app.strip()
        if not value:
            raise ActionError("Application name cannot be empty")
        lower = value.lower()
        allowlist = {
            "notepad": "notepad.exe",
            "calculator": "calc.exe",
            "explorer": "explorer.exe",
            "terminal": "powershell.exe",
            "powershell": "powershell.exe",
            "browser": "msedge.exe",
        }
        executable = allowlist.get(lower, value)
        resolved = shutil.which(executable)
        if resolved:
            subprocess.Popen([resolved], shell=False)
        elif sys.platform == "win32":
            subprocess.Popen([executable], shell=False)
        else:
            raise ActionError(f"Application not found: {value}")
        return executable

    def move_file(self, source: str, destination: str) -> str:
        src = Path(source).expanduser().resolve()
        dst = Path(destination).expanduser().resolve()
        if not src.exists():
            raise ActionError(f"Source does not exist: {src}")
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dst))
        return str(dst)

    def copy_file(self, source: str, destination: str) -> str:
        src = Path(source).expanduser().resolve()
        dst = Path(destination).expanduser().resolve()
        if not src.exists():
            raise ActionError(f"Source does not exist: {src}")
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(str(src), str(dst))
        return str(dst)
