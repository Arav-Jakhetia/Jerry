# Jerry — Personal AI Voice Assistant

Jerry is a Windows desktop voice assistant built with Python. Say **“Jerry”** to activate it, then speak a command. Jerry handles common desktop tasks locally and uses Google Gemini for conversational requests, with speech recognition powered by Groq Whisper.

## Features

- **Wake-word activation** — listens for the configured wake word, `jerry`
- **Speech recognition** — transcribes microphone audio with Groq Whisper
- **AI conversations** — uses Google Gemini for requests that are not handled by built-in commands
- **Text-to-speech** — speaks responses using the Windows-installed voices
- **Animated desktop HUD** — Tkinter interface runs alongside the voice listener
- **Desktop automation** — opens supported applications and websites, adjusts system volume, and can shut down or restart the PC after confirmation
- **System information** — reports CPU, RAM, and battery status
- **Local memory** — stores and recalls user facts in `jerry/jerry_memory.json`

## Tech stack

- Python 3.10+
- Tkinter
- Groq API (Whisper transcription)
- Google Gen AI SDK (Gemini)
- sounddevice and NumPy (microphone audio capture)
- pyttsx3 (text-to-speech)
- psutil, pycaw, and comtypes (Windows system information and audio controls)

## Requirements

- Windows 10 or later
- Python 3.10 or newer
- A working microphone and speakers
- A [Google AI Studio API key](https://aistudio.google.com/app/apikey)
- A [Groq API key](https://console.groq.com/keys)

> **Platform note:** Jerry uses Windows-specific application, audio, and power-management APIs. It is not currently designed for macOS or Linux.

## Getting started

### 1. Clone the repository

```bash
git clone https://github.com/Arav-Jakhetia/Jerry.git
cd Jerry
```

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt instead:

```bat
.venv\Scripts\activate.bat
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install numpy sounddevice groq google-genai pyttsx3 psutil pycaw comtypes
```

### 4. Configure API keys

Set both API keys as environment variables before launching Jerry.

PowerShell:

```powershell
$env:GEMINI_API_KEY = "your_gemini_api_key"
$env:GROQ_API_KEY = "your_groq_api_key"
```

Command Prompt:

```bat
set GEMINI_API_KEY=your_gemini_api_key
set GROQ_API_KEY=your_groq_api_key
```

Jerry reads these values from the environment in `jerry/config.py`. Keep API keys private; do not commit them to the repository.

### 5. Run Jerry

From the repository root:

```bash
python -m jerry.main
```

The HUD will open and the voice listener will run in the background. Say **“Jerry”** followed by a command. Press **Ctrl+C** in the terminal to stop the voice listener.

## Example commands

| Say | What Jerry does |
| --- | --- |
| “Jerry, what time is it?” | Announces the current time |
| “Jerry, what is the date?” | Announces today's date |
| “Jerry, open Chrome.” | Launches Chrome |
| “Jerry, open Calculator.” | Launches Windows Calculator |
| “Jerry, increase volume.” | Raises system volume |
| “Jerry, mute.” | Toggles system mute |
| “Jerry, what is my CPU usage?” | Reports CPU usage |
| “Jerry, how much RAM am I using?” | Reports memory usage |
| “Jerry, open YouTube.” | Opens YouTube in the browser |
| “Jerry, search for Python tutorials.” | Searches the web |
| “Jerry, remember my favorite color is blue.” | Saves a fact to local memory |
| “Jerry, what do you remember about my favorite color?” | Recalls a saved fact |

Requests that do not match a built-in command are sent to Gemini.

## Project structure

```text
Jerry/
├── jerry/
│   ├── __init__.py
│   ├── assistant.py   # Main assistant orchestration and voice interaction
│   ├── command.py     # Built-in desktop and system commands
│   ├── config.py      # API keys, model names, and wake word
│   ├── gemini.py      # Gemini client and conversational responses
│   ├── hud.py         # Tkinter desktop HUD
│   ├── listener.py    # Microphone capture and Whisper transcription
│   ├── main.py       # Application entry point
│   └── memory.py      # Local memory storage and retrieval
└── README.md
```

## Configuration

The assistant settings are defined in `jerry/config.py`:

- `WAKE_WORD` — activation word (default: `jerry`)
- `GEMINI_MODEL` — Gemini model (default: `gemini-2.5-flash`)
- `WHISPER_MODEL` — Groq transcription model (default: `whisper-large-v3-turbo`)

Change these values in the configuration file to customize Jerry's behavior.

## Privacy and security

- API keys are read from environment variables. Never publish keys or add them to commits.
- Personal memory is stored locally in `jerry/jerry_memory.json`.
- Voice audio is sent to Groq for transcription, and requests handled by the AI assistant are sent to Google Gemini.

## Troubleshooting

- **API key missing:** Set both `GEMINI_API_KEY` and `GROQ_API_KEY` in the same terminal session used to launch Jerry.
- **Microphone not detected:** Check Windows microphone permissions, select a working input device, and verify that the microphone is not being used exclusively by another application.
- **No audio output:** Check the Windows output device and confirm that a voice is installed for Windows text-to-speech.
- **Application does not open:** Confirm that the application is installed and available through Windows.

## Contributing

Contributions, bug reports, and feature suggestions are welcome. For substantial changes, open an issue first to discuss the proposed improvement.

## License

No license file is currently included in this repository. All rights remain with the repository owner unless a license is added.
