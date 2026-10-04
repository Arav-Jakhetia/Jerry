from google import genai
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
        self.chat = self.client.chats.create(
            model=GEMINI_MODEL,
            config={"system_instruction": SYSTEM_PROMPT, "temperature": 0.7})

    def ask(self, user_message: str) -> str:
        response = self.chat.send_message(user_message)

        return response.text

    def _build_conversation(self):
        messages = []
        for message in self.history:
            messages.append(f"{message['role']} {message['content']}")

        return "\n".join(messages)