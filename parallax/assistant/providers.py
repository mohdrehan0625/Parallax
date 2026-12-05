class LLMProvider:
    def __init__(self, config):
        self.config = config

    def reply(self, message: str) -> str:
        if self.config.provider == "openai" and self.config.openai_api_key:
            return self._openai_reply(message)
        if self.config.provider == "google" and self.config.google_api_key:
            return self._google_reply(message)
        return "LLM provider not configured. Set OPENAI_API_KEY or GOOGLE_API_KEY in .env."

    def _openai_reply(self, message: str) -> str:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.config.openai_api_key)
            response = client.responses.create(
                model=self.config.openai_model,
                instructions=f"You are {self.config.assistant_name}, a concise desktop assistant.",
                input=message,
            )
            return response.output_text
        except Exception as exc:
            return f"OpenAI request failed: {exc}"

    def _google_reply(self, message: str) -> str:
        try:
            import google.generativeai as genai
            genai.configure(api_key=self.config.google_api_key)
            model = genai.GenerativeModel(self.config.google_model)
            response = model.generate_content(message)
            return response.text
        except Exception as exc:
            return f"Google request failed: {exc}"
