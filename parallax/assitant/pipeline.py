import asyncio
import sys


class AssistantPipeline:
    def __init__(self, config, provider, tools, state):
        self.config = config
        self.provider = provider
        self.tools = tools
        self.state = state
        self.recognizer = None
        self.microphone = None
        self.tts = None

    def _initialize_microphone(self):
        try:
            import speech_recognition as sr
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
            return True
        except Exception as exc:
            print(f"[Voice] Microphone unavailable: {exc}")
            return False

    def _initialize_tts(self):
        try:
            import pyttsx3
            self.tts = pyttsx3.init()
            return True
        except Exception as exc:
            print(f"[Voice] TTS unavailable: {exc}")
            return False

    def speak(self, text: str):
        print(f"{self.config.assistant_name}: {text}")
        if self.tts:
            try:
                self.tts.say(text)
                self.tts.runAndWait()
            except Exception:
                pass

    async def run(self, stop_event):
        self._initialize_tts()
        microphone_ok = self._initialize_microphone()

        if not microphone_ok:
            print("[Voice] Running in console fallback. Type a request and press Enter.")

        while not stop_event.is_set():
            if not self.state.voice_enabled():
                await asyncio.sleep(0.2)
                continue

            text = await asyncio.to_thread(self._listen_once, microphone_ok)
            if stop_event.is_set() or not text:
                continue

            text = text.strip()
            wake_word = self.config.wake_word
            if wake_word not in text.lower():
                continue

            command = text.lower().replace(wake_word, "", 1).strip(" ,:.-")
            if not command:
                self.speak("I am listening.")
                command = await asyncio.to_thread(self._listen_once, microphone_ok)
                if not command:
                    continue

            tool_reply = self.tools.handle(command)
            if tool_reply:
                reply = tool_reply
            else:
                reply = await asyncio.to_thread(self.provider.reply, command)
            self.speak(reply)

    def _listen_once(self, microphone_ok: bool):
        if not microphone_ok:
            try:
                return input("Parallax> ").strip()
            except (EOFError, KeyboardInterrupt):
                return ""

        try:
            import speech_recognition as sr
            with self.microphone as source:
                print("[Voice] Listening...")
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=12)
            return self.recognizer.recognize_google(audio, language=self.config.language)
        except sr.WaitTimeoutError:
            return ""
        except sr.UnknownValueError:
            return ""
        except Exception as exc:
            print(f"[Voice] Recognition error: {exc}")
            return ""
