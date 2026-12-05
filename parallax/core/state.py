from threading import RLock


class OperationMode:
    """Thread-safe runtime gates shared by vision and voice loops."""

    def __init__(self, mode: str = "all"):
        if mode not in {"all", "vision", "voice"}:
            raise ValueError("mode must be 'all', 'vision', or 'voice'")
        self._mode = mode
        self._vision_enabled = mode in {"all", "vision"}
        self._voice_enabled = mode in {"all", "voice"}
        self._lock = RLock()

    @property
    def mode(self) -> str:
        with self._lock:
            return self._mode

    def vision_enabled(self) -> bool:
        with self._lock:
            return self._vision_enabled

    def voice_enabled(self) -> bool:
        with self._lock:
            return self._voice_enabled

    def set_vision(self, enabled: bool) -> None:
        with self._lock:
            self._vision_enabled = bool(enabled)

    def set_voice(self, enabled: bool) -> None:
        with self._lock:
            self._voice_enabled = bool(enabled)

    def toggle_vision(self) -> bool:
        with self._lock:
            self._vision_enabled = not self._vision_enabled
            return self._vision_enabled

    def toggle_voice(self) -> bool:
        with self._lock:
            self._voice_enabled = not self._voice_enabled
            return self._voice_enabled
