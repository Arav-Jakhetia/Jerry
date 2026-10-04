# Jerry AI Voice Assistant

Jerry is a Python desktop voice assistant for Windows. It listens for the wake word **“Jerry”**, transcribes spoken commands, handles common desktop tasks, and uses Google Gemini to answer other requests. Its animated Tkinter HUD runs alongside voice input, and responses are spoken aloud.

## Features

- Wake-word voice interaction using Groq Whisper transcription
- AI responses powered by Google Gemini
- Spoken responses through the system text-to-speech engine
- Animated Tkinter HUD
- Built-in commands for time, date, applications, volume, system information, websites, and web searches
- Simple local memory commands, saved in `jerry/jerry_memory.json`

## Requirements

- Windows
- Python 3.10 or newer
- A microphone and speakers
- API keys for [Google Gemini](https://ai.google.dev/) and [Groq](https://console.groq.com/)

The HUD opens while Jerry listens in the background. Say **“Jerry”** followed by a command. For example: “Jerry, what time is it?” or “Jerry, open Chrome.”

## Example commands

- “Jerry, what is the date?”
- “Jerry, open Calculator.”
- “Jerry, increase volume.”
- “Jerry, what is my CPU usage?”
- “Jerry, open YouTube.”
- “Jerry, search for Python tutorials.”
- “Jerry, remember my favorite color is blue.”
- “Jerry, what do you remember about my favorite color?”

Commands that are not handled directly are sent to Gemini. Memory is stored locally in `jerry/jerry_memory.json`.

## Configuration

The wake word and AI model names are set in `jerry/config.py`. Jerry currently uses `gemini-2.5-flash` and `whisper-large-v3-turbo`. The text-to-speech voice is selected from voices installed on Windows in `jerry/assistant.py`.
