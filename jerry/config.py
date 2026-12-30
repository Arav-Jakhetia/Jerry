import os

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Gemini 4 Hydrogen is Google's current fast, general-purpose model.
# Override GEMINI_MODEL in the environment if you want to test another model.
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-4-hydrogen")
WHISPER_MODEL = "whisper-large-v3-turbo"

WAKE_WORD = "jerry"

if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY is missing from .env")

if not GROQ_API_KEY:
    raise RuntimeError("GROQ_API_KEY is missing from .env")
