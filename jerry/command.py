import datetime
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
    APP_ALIASES = {
        "notepad": ("notepad.exe", "Notepad"),
        "calculator": ("calc.exe", "Calculator"),
        "chrome": ("chrome.exe", "Chrome"),
    }

    def handle(self, command: str):
        original_command = command.strip()
        command = original_command.lower().strip()

        create_match = re.match(
            r"^(?:jerry\\s+)?create\\s+(?:a\\s+|an\\s+)?(.+?)\\s+in\\s+(.+?)\\s*[.!?]*$",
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

    def get_time(self):
        now = datetime.datetime.now()
        return f"The time is {now.strftime('%I:%M %p')}."

    def get_date(self):
        now = datetime.datetime.now()
        return f"Today is {now.strftime('%A, %B %d, %Y')}."

    def create_file(self, file_name, directory):
        """Create a new, empty file in an existing directory without overwriting."""
        file_name = os.path.expandvars(os.path.expanduser(file_name.strip()))
        directory = os.path.expandvars(os.path.expanduser(directory.strip()))

        # The command accepts a filename, not a second path.
        if not file_name or file_name in (".", "..") or "/" in file_name or "\\\\" in file_name:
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