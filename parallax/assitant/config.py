import os
from dotenv import load_dotenv

load_dotenv()


class AssistantConfig:
    def __init__(self):
        self.provider = os.getenv("LLM_PROVIDER", "openai").lower()
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.google_api_key = os.getenv("GOOGLE_API_KEY")
        self.openai_model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.google_model = os.getenv("GOOGLE_MODEL", "gemini-1.5-flash")
        self.assistant_name = os.getenv("ASSISTANT_NAME", "Parallax")
        self.user_name = os.getenv("USER_NAME", "User")
        self.wake_word = os.getenv("PARALLAX_WAKE_WORD", "parallax").lower()
        self.language = os.getenv("ASSISTANT_LANGUAGE", "en-US")
        self.livekit_url = os.getenv("LIVEKIT_URL")
        self.livekit_api_key = os.getenv("LIVEKIT_API_KEY")
        self.livekit_api_secret = os.getenv("LIVEKIT_API_SECRET")
