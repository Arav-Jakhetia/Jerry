import threading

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

    def ask(self, user_message: str) -> str:
        # Voice and GUI chat can call Gemini from separate worker threads.
        # Serialize turns so the shared chat history cannot be interleaved.
        with self._chat_lock:
            response = self.chat.send_message(user_message)

        return response.text or "I couldn't generate a response."
