import datetime
import json
import os
import re
import subprocess
from ctypes import POINTER, cast
from urllib.parse import quote
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
import psutil
import webbrowser
from jerry.memory import JerryMemory

class CommandHandler:
    def __init__(self, ai=None):
        self.ai = ai

    APP_ALIASES = {
        "notepad": ("notepad.exe", "Notepad"),
        "calculator": ("calc.exe", "Calculator"),
        "chrome": ("chrome.exe", "Chrome"),
    }

    def handle(self, command: str):
        original_command = command.strip()
        command = original_command.lower().strip()

        program_match = re.match(
            r"^(?:(?:i\s+)?(?:want\s+to\s+)?(?:create|write|build|make)\s+)(?:a\s+|an\s+)?(.+)$",
            original_command,
            re.IGNORECASE,
        )
        if program_match and re.search(r"\b(program|app|application|script|website|game|tool)\b", program_match.group(1), re.IGNORECASE):
            return self.create_program(program_match.group(1).strip())

        folder_match = re.match(
            r"^(?:jerry\s+)?(?:create|make)\s+(?:a\s+)?folder\s+(.+?)\s+in\s+(.+?)\s*[.!?]*$",
            original_command,
            re.IGNORECASE,
        )
        if folder_match:
            return self.create_folder(
                folder_match.group(1).strip().strip('"\''),
                folder_match.group(2).strip().strip('"\''),
            )

        common_folder_match = re.match(
            r"^(?:please\s+)?(?:open|show|go to)\s+(?:my\s+)?(downloads|documents|desktop|pictures|music|videos)\s*(?:folder)?[.!?]*$",
            command,
        )
        if common_folder_match:
            return self.open_common_folder(common_folder_match.group(1))

        create_match = re.match(
            r"^(?:jerry\s+)?create\s+(?:a\s+|an\s+)?(.+?)\s+in\s+(.+?)\s*[.!?]*$",
            original_command,
            re.IGNORECASE,
        )
        if create_match:
            file_name = create_match.group(1).strip().strip("\\\"'")
            directory = create_match.group(2).strip().strip("\\\"'")
            return self.create_file(file_name, directory)

        drive_match = re.search(
            r"\b(?:open|show|browse|go to)\s+(?:the\s+)?(?:([a-z])\s*drive|drive\s+([a-z])|([a-z]):)\b",
            command,
        )
        if drive_match:
            drive_letter = next(group for group in drive_match.groups() if group)
            return self.open_drive(drive_letter)

        path_match = re.match(
            r"^(?:please\s+)?(?:open|show|browse)\s+(.+)$",
            original_command,
            re.IGNORECASE,
        )
        if path_match:
            candidate = path_match.group(1).strip().strip('"\'').rstrip(" .!?")
            if re.match(r"^(?:[a-zA-Z]:[\\/]|\\\\)", candidate):
                return self.open_path(candidate)

        if any(phrase in command for phrase in ("save the screenshot", "save screenshot", "save selected screenshot", "save the snip")):
            return self.save_clipboard_screenshot()

        screenshot_triggers = (
            "screenshot", "screen shot", "capture screen", "capture my screen",
            "take a screen capture",
        )
        if any(trigger in command for trigger in screenshot_triggers):
            if any(word in command for word in ("read", "text", "ocr", "extract")):
                return self.read_screenshot_text()
            if any(word in command for word in ("latest", "last", "recent")) and any(word in command for word in ("open", "show", "view")):
                return self.open_latest_screenshot()
            if any(word in command for word in ("area", "region", "part", "selected")):
                return self.capture_selected_region()
            return self.take_screenshot()

        if re.match(r"^(?:please\\s+)?(?:recommend|suggest)\\s+(?:me\\s+)?(?:a\\s+)?(?:movie|movies|film|films|show|shows|series|something\\s+to\\s+watch)\\b", command) or any(phrase in command for phrase in ("movie recommendations", "show recommendations", "what should i watch")):
            return self.recommend_movies(command)

        if "time" in command:
            return self.get_time()

        if "date" in command:
            return self.get_date()

        for alias, (executable, name) in self.APP_ALIASES.items():
            if alias in command:
                return self.open_app(executable, name)

        if "volume up" in command or "increase volume" in command:
            return self.change_volume(0.10)

        if "volume down" in command or "decrease volume" in command:
            return self.change_volume(-0.10)

        if "mute" in command:
            return self.toggle_mute()

        if any(word in command for word in ("cpu", "ram", "memory", "battery")):
            return self.system_info(command)

        if any(site in command for site in ("youtube", "google", "github", "gmail")):
            return self.open_website(command)

        if any(command.startswith(prefix) for prefix in ("search ", "search for ", "google ", "look up ", "find ")):
            return self.web_search(command)

        if "shutdown" in command:
            if self.confirm_action("shut down the computer"):
                subprocess.run(["shutdown", "/s", "/t", "0"])
                return "Shutting down."

            return "Shutdown cancelled."

        if "restart" in command:
            if self.confirm_action("restart the computer"):
                subprocess.run(["shutdown", "/r", "/t", "0"])
                return "Restarting."

            return "Restart cancelled."

        if (command.startswith("remember ") or command.startswith("what do you remember about ")or command.startswith("forget ")):
            return self.memory_command(command)

    def screenshot_directory(self):
        return os.path.join(os.path.expanduser("~"), "Pictures", "Screenshots")

    def take_screenshot(self):
        """Capture the full desktop and save it with a timestamp."""
        try:
            from PIL import ImageGrab
            directory = self.screenshot_directory()
            os.makedirs(directory, exist_ok=True)
            filename = datetime.datetime.now().strftime("Jerry_%Y%m%d_%H%M%S.png")
            path = os.path.join(directory, filename)
            ImageGrab.grab(all_screens=True).save(path, "PNG")
            return f"Screenshot saved: {path}"
        except ImportError:
            return "Screenshot support needs Pillow. Install it with: python -m pip install Pillow."
        except Exception as error:
            return f"I couldn't take the screenshot: {error}."

    def capture_selected_region(self):
        """Open Windows Snipping Tool to select a screen region."""
        try:
            subprocess.Popen(["SnippingTool.exe", "/clip"])
            return "Snipping Tool is open. Select an area, then say 'Jerry, save screenshot' to save it."
        except FileNotFoundError:
            return "Windows Snipping Tool wasn't found on this PC."
        except Exception as error:
            return f"I couldn't start the screen snip: {error}."

    def save_clipboard_screenshot(self):
        """Save an image currently copied to the Windows clipboard."""
        try:
            from PIL import ImageGrab
            image = ImageGrab.grabclipboard()
            if image is None or not hasattr(image, "save"):
                return "I couldn't find an image in the clipboard. Select an area with Snipping Tool first."
            directory = self.screenshot_directory()
            os.makedirs(directory, exist_ok=True)
            filename = datetime.datetime.now().strftime("Jerry_Region_%Y%m%d_%H%M%S.png")
            path = os.path.join(directory, filename)
            image.save(path, "PNG")
            return f"Selected screenshot saved: {path}"
        except ImportError:
            return "Screenshot support needs Pillow. Install it with: python -m pip install Pillow."
        except Exception as error:
            return f"I couldn't save the selected screenshot: {error}."

    def open_latest_screenshot(self):
        directory = self.screenshot_directory()
        if not os.path.isdir(directory):
            return "You don't have any saved Jerry screenshots yet."
        files = [
            os.path.join(directory, name) for name in os.listdir(directory)
            if name.lower().endswith((".png", ".jpg", ".jpeg", ".bmp"))
        ]
        if not files:
            return "You don't have any saved Jerry screenshots yet."
        return self.open_path(max(files, key=os.path.getmtime))

    def read_screenshot_text(self):
        """Run OCR on the newest saved Jerry screenshot."""
        directory = self.screenshot_directory()
        if not os.path.isdir(directory):
            return "You don't have any saved Jerry screenshots to read."
        files = [
            os.path.join(directory, name) for name in os.listdir(directory)
            if name.lower().endswith((".png", ".jpg", ".jpeg", ".bmp"))
        ]
        if not files:
            return "You don't have any saved Jerry screenshots to read."
        latest = max(files, key=os.path.getmtime)
        try:
            from PIL import Image
            import pytesseract
            with Image.open(latest) as image:
                extracted = pytesseract.image_to_string(image).strip()
            if not extracted:
                return f"I couldn't detect readable text in {os.path.basename(latest)}."
            return f"Text from {os.path.basename(latest)}: {extracted[:4000]}"
        except ImportError:
            return "OCR needs Pillow and pytesseract. Install them with: python -m pip install Pillow pytesseract."
        except Exception as error:
            return f"OCR couldn't read the screenshot. Install Tesseract OCR if needed: {error}."

    def recommend_movies(self, request):
        """Generate personalized movie and TV recommendations with Gemini."""
        if self.ai is None:
            return "Movie recommendations are unavailable because the AI service isn't connected."

        prompt = f"""
Act as a thoughtful movie and TV recommendation assistant.
The user's request is: {request}

Recommend 5 suitable movies or TV shows. For each, include:
- Title and release year
- Movie or TV show, plus genre
- A spoiler-free one-sentence description
- A short reason it may be worth watching

Vary the choices where appropriate. If the user specified a genre, mood,
language, actor, decade, or similar preference, follow it closely. If no
preferences were given, provide a balanced mix of widely appreciated choices.
Keep the answer concise and easy to understand when read aloud. Do not invent
streaming availability or claim a title is on a particular service.
End by inviting the user to specify a mood or genre for more tailored picks.
"""
        try:
            return self.ai.ask(prompt)
        except Exception as error:
            return f"I couldn't get movie recommendations right now: {error}."

    def get_time(self):
        now = datetime.datetime.now()
        return f"The time is {now.strftime('%I:%M %p')}."

    def get_date(self):
        now = datetime.datetime.now()
        return f"Today is {now.strftime('%A, %B %d, %Y')}."

    def create_program(self, request):
        """Generate a program with Gemini, save it, and open it in VS Code."""
        if self.ai is None:
            return "Program generation is unavailable right now."

        # An explicit Windows path after 'in' is optional. Otherwise use a
        # dedicated folder under the user's Documents directory.
        directory = None
        match = re.search(r"\s+in\s+((?:[a-zA-Z]:[\\/]|\\\\).+)$", request, re.IGNORECASE)
        if match:
            directory = match.group(1).strip().strip('"\\'')
            request = request[:match.start()].strip()

        if not directory:
            directory = os.path.join(os.path.expanduser("~"), "Documents", "JerryProjects")
        directory = os.path.abspath(os.path.expandvars(os.path.expanduser(directory)))

        try:
            os.makedirs(directory, exist_ok=True)
            result = self.ai.generate_program(request)
            filename = os.path.basename(result["filename"])
            if not filename or filename in (".", "..") or filename != result["filename"] or not re.fullmatch(r"[\w .-]+", filename):
                return "I generated an invalid file name, so I stopped without saving it."
            if not os.path.splitext(filename)[1]:
                return "I couldn't determine the program's file extension. Please specify a language, such as Python or JavaScript."
            file_path = os.path.join(directory, filename)
            with open(file_path, "x", encoding="utf-8", newline="") as file:
                file.write(result["code"])
        except FileExistsError:
            return f"{filename} already exists in {directory}; I didn't overwrite it."
        except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
            return f"I couldn't create the program: {error}."
        except Exception as error:
            return f"Program generation failed: {error}."

        try:
            subprocess.Popen(["code", "--reuse-window", file_path])
        except FileNotFoundError:
            return f"Created {filename}, but VS Code's 'code' command isn't on PATH. Open this file manually: {file_path}"
        return f"Created {filename} and opened it in Visual Studio Code. Location: {file_path}"

    def create_file(self, file_name, directory):
        """Create a new, empty file in an existing directory without overwriting."""
        file_name = os.path.expandvars(os.path.expanduser(file_name.strip()))
        directory = os.path.expandvars(os.path.expanduser(directory.strip()))

        # The command accepts a filename, not a second path.
        if not file_name or file_name in (".", "..") or "/" in file_name or "\\" in file_name:
            return "Please say a file name, then the directory where I should create it."

        directory_path = os.path.abspath(directory)
        if not os.path.isdir(directory_path):
            return f"I couldn't find the directory: {directory}."

        file_path = os.path.join(directory_path, file_name)
        try:
            with open(file_path, "x", encoding="utf-8"):
                pass
        except FileExistsError:
            return f"{file_name} already exists in that directory, so I didn't overwrite it."
        except (OSError, ValueError) as error:
            return f"I couldn't create {file_name}: {error}."

        return f"Created {file_name} in {directory_path}."

    def create_folder(self, folder_name, directory):
        """Create a new folder without modifying an existing folder."""
        folder_name = folder_name.strip().strip('"').strip("'")
        directory = os.path.abspath(
            os.path.expandvars(os.path.expanduser(directory.strip().strip('"').strip("'")))
        )
        invalid_chars = '<>:"/\\|?*'
        if not folder_name or folder_name in (".", "..") or any(char in folder_name for char in invalid_chars):
            return "That folder name isn't valid for Windows."
        if not os.path.isdir(directory):
            return f"I couldn't find the parent directory: {directory}."
        folder_path = os.path.join(directory, folder_name)
        try:
            os.mkdir(folder_path)
        except FileExistsError:
            return f"A file or folder named {folder_name} already exists there."
        except OSError as error:
            return f"I couldn't create that folder: {error}."
        return f"Created folder {folder_name} in {directory}."

    def open_common_folder(self, folder_name):
        """Open a standard Windows user folder."""
        known_folders = {
            "downloads": "Downloads",
            "documents": "Documents",
            "desktop": "Desktop",
            "pictures": "Pictures",
            "music": "Music",
            "videos": "Videos",
        }
        path = os.path.join(os.path.expanduser("~"), known_folders[folder_name.lower()])
        return self.open_path(path)

    def open_path(self, path):
        """Open an existing file or folder with its Windows default application."""
        path = os.path.abspath(
            os.path.expandvars(os.path.expanduser(path.strip().strip('"').strip("'")))
        )
        if not os.path.exists(path):
            return f"I couldn't find: {path}."
        try:
            os.startfile(path)
        except OSError as error:
            return f"I couldn't open that location: {error}."
        return f"Opening {path}."

    def open_drive(self, drive_letter):
        """Open a requested Windows drive in File Explorer."""
        drive_path = f"{drive_letter.upper()}:\\"

        if not os.path.exists(drive_path):
            return f"Drive {drive_letter.upper()}: is not available."

        subprocess.Popen(["explorer", drive_path])
        return f"Opening {drive_letter.upper()} drive."

    def open_app(self, executable, name):
        subprocess.Popen(executable)
        return f"Opening {name}."

    def change_volume(self, amount):
        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(
            IAudioEndpointVolume._iid_,
            CLSCTX_ALL,
            None
        )
        volume = cast(interface, POINTER(IAudioEndpointVolume))
        current = volume.GetMasterVolumeLevelScalar()
        new_volume = max(0.0, min(1.0, current + amount))

        volume.SetMasterVolumeLevelScalar(new_volume, None)

        return f"Volume set to {int(new_volume * 100)}%."

    def toggle_mute(self):
        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(
            IAudioEndpointVolume._iid_,
            CLSCTX_ALL,
            None
        )
        volume = cast(interface, POINTER(IAudioEndpointVolume))
        muted = volume.GetMute()

        volume.SetMute(not muted, None)

        return "Muted." if not muted else "Unmuted."

    def system_info(self, command):
        if "cpu" in command:
            usage = psutil.cpu_percent(interval=1)
            return f"CPU usage is {usage}%."

        if "ram" in command or "memory" in command:
            memory = psutil.virtual_memory()
            return f"Memory usage is {memory.percent}%."

        if "battery" in command:
            battery = psutil.sensors_battery()

            if battery is None:
                return "Battery information is not available."

            return f"Battery is at {battery.percent}%."

        return None

    def open_website(self, command):
        websites = {
            "youtube": "https://www.youtube.com",
            "google": "https://www.google.com",
            "github": "https://github.com",
            "gmail": "https://mail.google.com",
        }

        for name, url in websites.items():
            if name in command:
                webbrowser.open(url)
                return f"Opening {name}."

        return None

    def web_search(self, command):
        prefixes = {
            "search for ",
            "search ",
            "google ",
            "look up ",
            "find "
        }
        query = command

        for prefix in prefixes:
            if command.startswith(prefix):
                query = command[len(prefix):].strip()
                break

        if not query:
            return "What would you like me to search for?"

        url = "https://google.com/search=?q=" + quote(query)

        webbrowser.open(url)

        return f"Searching for {query}."

    def confirm_action(self, action):
        answer = input(f"Jerry: Are you sure you want to {action}? (yes/no): ")

        if answer.lower().strip() in ("yes", "y"):
            return True

        return False

    def memory_command(self, command):
        if command.startswith("remember "):
            content = command[9:].strip()

            if " is " in content:
                key, value = content.split(" is ", 1)
                self.memory.remember(key.strip(), value.strip())
                return f"I'll remember that {key.strip()} is {value.strip()}."

            return "Tell me what you want me to remember."

        if command.startswith("what do you remember about "):
            key = command[len("what do you remember about "):].strip()
            value = self.memory.recall(key)

            if value:
                return f"{key} is {value}."

            return f"I don't remember anything about {key}."

        if command.startswith("forgot "):
            key = command[7:].strip()

            if self.memory.forgot(key):
                return f"I've forgotten {key}."

            return f"I don't have anything stored about {key}."

        return None