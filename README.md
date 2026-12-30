# Jerry — Personal AI Voice Assistant

Jerry is a Windows desktop voice assistant built with Python. Say **“Jerry”** to activate it, then speak a command. Jerry handles common desktop tasks locally and uses Google Gemini for conversational requests, with speech recognition powered by Groq Whisper.

## Features

- **Fullscreen chat UI** — send typed messages from the desktop HUD and see the conversation alongside the animated visualizer
- **Wake-word activation** — listens for the configured wake word, `jerry`
- **Speech recognition** — transcribes microphone audio with Groq Whisper, with selectable English, Hindi, Spanish, French, German, Italian, Portuguese, Japanese, Korean, Chinese and Arabic recognition
- **Language switching** — change Jerry's recognition language by voice or typed command; selects a matching installed Windows text-to-speech voice when available
- **Voice profiles** — enroll speaker profiles, recognize enrolled users on later voice commands, and answer “Who am I?”; voice embeddings are stored locally
- **AI conversations** — uses Google Gemini 4 Hydrogen by default
- **Text-to-speech** — speaks responses using the Windows-installed voices
- **Animated desktop HUD** — fullscreen Tkinter interface runs alongside the voice listener; press F11 to toggle fullscreen and Esc to leave it
- **Desktop automation** — opens supported applications, websites, drives, arbitrary files/folders, and common Windows folders; creates folders and empty files at requested paths; adjusts volume; and can shut down or restart the PC after confirmation
- **AI program generation** — creates requested programs with Gemini, saves them in `Documents\\JerryProjects` by default (or a specified folder), and opens the source file in Visual Studio Code
- **System information** — reports CPU, RAM, and battery status
- **AI movie recommendations** — recommends movies and TV shows based on a requested genre, mood, language, or other preferences
- **Local memory** — stores and recalls user facts in `jerry/jerry_memory.json`

## Tech stack

- Python 3.10+
- Tkinter
- Google Gen AI SDK (`google-genai >= 3.3.0`)
- Groq API (Whisper transcription)
- sounddevice and NumPy (microphone audio capture)
- Pillow (screenshot capture and image handling)
- pytesseract plus the Tesseract OCR application (optional screenshot text extraction)
- pyttsx3 (text-to-speech)
- Resemblyzer (local speaker recognition; its pretrained model is downloaded on first use)
- psutil, pycaw, and comtypes (Windows system information and audio controls)

## Requirements

- Windows 10 or later
- Python 3.10 or newer
- A working microphone and speakers
- A [Google AI Studio API key](https://aistudio.google.com/app/apikey)
- A [Groq API key](https://console.groq.com/keys)

Install or upgrade the Gemini SDK with:

```powershell
python -m pip install --upgrade "google-genai>=3.3.0" Pillow pytesseract resemblyzer
```

> **OCR note:** To use screenshot text extraction, install the Tesseract OCR application for Windows as well as the Python packages above.
>
> **Platform note:** Jerry uses Windows-specific application, audio, and power-management APIs. It is not currently designed for macOS or Linux.

## Example commands

| Say | What Jerry does |
| --- | --- |
| “Jerry, recommend a movie.” | Suggests five movies or shows with spoiler-free descriptions |
| “Jerry, recommend a sci-fi series.” | Suggests shows matching the requested genre |
| “Jerry, what should I watch when I want something funny?” | Recommends titles matching the requested mood |
| “Jerry, switch to Hindi.” | Switches speech recognition to Hindi and selects an installed Hindi TTS voice when available |
| “Jerry, switch to English.” | Switches speech recognition back to English |
| “Jerry, switch to Spanish.” | Switches speech recognition to Spanish |
| “Jerry, remember my voice as Alex.” | Enrolls the current speaker under the name Alex |
| “Jerry, who am I?” | Identifies the speaker if their voice has been enrolled |
| “Jerry, what time is it?” | Announces the current time |
| “Jerry, what is the date?” | Announces today's date |
| “Jerry, open Chrome.” | Launches Chrome |
| “Jerry, open Calculator.” | Launches Windows Calculator |
| “Jerry, open C drive.” | Opens the requested Windows drive |
| “Jerry, open Downloads.” | Opens a common Windows user folder |
| “Jerry, open C:\\Projects\\demo.py.” | Opens an existing file or folder |
| “Jerry, create folder MyProject in D:\\Projects.” | Creates a new folder without overwriting anything |
| “Jerry, create notes.txt in C:\\Notes.” | Creates a new empty file |
| “Jerry, create a Python calculator app.” | Generates a program with Gemini and opens it in VS Code |
| “Jerry, take a screenshot.” | Saves a full-screen PNG in Pictures\\Screenshots |
| “Jerry, screenshot this area.” | Opens Windows Snipping Tool; select an area, then say “Jerry, save screenshot” |
| “Jerry, open latest screenshot.” | Opens the most recently saved screenshot |
| “Jerry, read screenshot text.” | Extracts text from the latest saved screenshot with OCR |
| “Jerry, increase volume.” | Raises system volume |
| “Jerry, mute.” | Toggles system mute |
| “Jerry, what is my CPU usage?” | Reports CPU usage |
| “Jerry, how much RAM am I using?” | Reports memory usage |
| “Jerry, open YouTube.” | Opens YouTube in the browser |
| “Jerry, search for Python tutorials.” | Searches the web |
| “Jerry, remember my favorite color is blue.” | Saves a fact to local memory |
| “Jerry, what do you remember about my favorite color?” | Recalls a saved fact |

Requests that do not match a built-in command are sent to Gemini.

## Configuration

The assistant settings are defined in `jerry/config.py`:

- `WAKE_WORD` — activation word (default: `jerry`)
- `GEMINI_MODEL` — Gemini model (default: `gemini-4-hydrogen`)
- `WHISPER_MODEL` — Groq transcription model (default: `whisper-large-v3-turbo`)

You can override the Gemini model without editing code by setting `GEMINI_MODEL` in your environment. Jerry uses LOW thinking for quicker voice/chat replies. Gemini's default HIGH thinking level is intentionally reduced for a more responsive desktop assistant.

## Privacy and security

- API keys are read from environment variables. Never publish keys or add them to commits.
- Personal memory is stored locally in `jerry/jerry_memory.json`.
- Speaker voice embeddings are stored locally in `jerry/voice_profiles.json`; raw microphone recordings are not saved by the profile feature.
- Voice recognition is approximate and may confuse similar voices or struggle with short/noisy samples. Enroll each person separately in a quiet environment.
- Voice audio is sent to Groq for transcription, and requests handled by the AI assistant are sent to Google Gemini.

## Troubleshooting

- **API key missing:** Set both `GEMINI_API_KEY` and `GROQ_API_KEY` in the same terminal session used to launch Jerry.
- **Gemini model access error:** Confirm that your Google AI Studio project has access to the configured model and that the Gemini API is enabled for the key.
- **Microphone not detected:** Check Windows microphone permissions, select a working input device, and verify that the microphone is not being used exclusively by another application.
- **No audio output:** Check the Windows output device and confirm that a voice is installed for Windows text-to-speech.
- **Application does not open:** Confirm that the application is installed and available through Windows.

## Contributing

Contributions, bug reports, and feature suggestions are welcome. For substantial changes, open an issue first to discuss the proposed improvement.

## License

No license file is currently included in this repository. All rights remain with the repository owner unless a license is added.
