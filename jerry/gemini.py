import threading
import json

from google import genai
from google.genai import types

from jerry.config import GEMINI_API_KEY, GEMINI_MODEL


SYSTEM_PROMPT = """
You are Jerry, a personal AI assistant.

Your personality:
- Intelligent
- Calm
- Helpful
- Concise
- Professional
- Friendly

You are inspired by futuristic AI assistants such as JARVIS,
but you are your own assistant named Jerry.

Rules:
- Give clear and useful answers.
- Don't unnecessarily repeat yourself.
- Keep simple questions concise.
- For complex questions, explain them properly.
"""


class GeminiAI:
    def __init__(self):
        self.client = genai.Client(api_key=GEMINI_API_KEY)
        self._chat_lock = threading.Lock()
        self.chat = self.client.chats.create(
            model=GEMINI_MODEL,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0.7,
                # Hydrogen defaults to HIGH thinking. LOW keeps a desktop
                # voice assistant responsive while retaining model reasoning.
                thinking_config=types.ThinkingConfig(thinking_level="LOW"),
            ),
        )

    @property
    def model(self):
        return GEMINI_MODEL

    def generate_program(self, request: str) -> dict:
        """Return generated source as a JSON object with filename and code."""
        prompt = f"""
Create a complete, working program for this request:
{request}

Return ONLY a valid JSON object with exactly these string fields:
- filename: a sensible filename including the correct extension
- code: the complete source code

Do not use Markdown fences. Include helpful comments, basic error handling,
and keep the implementation focused on the request. Do not include install
commands or explanations outside the source code.
"""
        with self._chat_lock:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.2,
                    response_mime_type="application/json",
                ),
            )
        data = json.loads(response.text or "{}")
        if not isinstance(data.get("filename"), str) or not isinstance(data.get("code"), str) or not data["code"].strip():
            raise ValueError("The AI did not return a valid filename and program.")
        return data

    def ask(self, user_message: str) -> str:
        # Voice and GUI chat can call Gemini from separate worker threads.
        # Serialize turns so the shared chat history cannot be interleaved.
        with self._chat_lock:
            response = self.chat.send_message(user_message)

        return response.text or "I couldn't generate a response."
