from jerry.command import CommandHandler
from jerry.config import WAKE_WORD
from jerry.gemini import GeminiAI
from jerry.listener import VoiceListener
from jerry.memory import JerryMemory
import pyttsx3


class Jerry:
    def __init__(self, hud=None):
        self.hud = hud
        self.ai = GeminiAI()
        self.listener = VoiceListener()
        self.commands = CommandHandler()
        self.memory = JerryMemory()
        self.speaker = pyttsx3.init()
        voices = self.speaker.getProperty("voices")
        if voices:
            self.speaker.setProperty("voice", voices[0].id)
        self.speaker.setProperty("rate", 165)
        self.speaker.setProperty("volume", 1.0)

    def process(self, message, speak=True):
        if not message:
            return

        if self.hud:
            self.hud.set_status("●  THINKING", "#65d8ff")

        response = self.commands.handle(message)
        if response is None:
            relevant_memories = self.memory.search(message)
            if relevant_memories:
                memory_context = "\n".join(
                    f"{key}: {value}" for key, value in relevant_memories.items()
                )
                message = (
                    "Relevant memories about the user:\n"
                    f"{memory_context}\n\nUser request:\n{message}"
                )
            response = self.ai.ask(message)

        response = str(response or "I couldn't generate a response.")
        print(f"Jerry: {response}")
        if self.hud:
            self.hud.add_message("Jerry", response)
            self.hud.set_status("●  READY  —  Say “Jerry” or type below")
        if speak:
            self.speaker.say(response)
            self.speaker.runAndWait()
        return response

    def extract_command(self, text):
        if not text:
            return None
        text = text.strip()
        lower_text = text.lower()
        wake_word = WAKE_WORD.lower()
        start = lower_text.find(wake_word)
        if start < 0:
            return None
        return text[start + len(wake_word):].strip(" ,.!?;:-")

    def handle_chat_message(self, message):
        self.process(message, speak=False)

    def run_voice(self):
        print('Jerry is listening for the wake word "Jerry"...')
        while True:
            try:
                text = self.listener.listen()
                command = self.extract_command(text)
                if command is None:
                    continue

                if not command:
                    if self.hud:
                        self.hud.set_status("●  LISTENING FOR COMMAND", "#65d8ff")
                    command = self.listener.listen().strip()
                    if not command:
                        if self.hud:
                            self.hud.set_status("●  READY")
                        continue

                if self.hud:
                    self.hud.add_message("You", command)
                self.process(command, speak=True)
            except KeyboardInterrupt:
                print("\nJerry shutting down...")
                break
            except Exception as error:
                print(f"Jerry error: {error}")
                if self.hud:
                    self.hud.add_message("Jerry", f"Sorry, something went wrong: {error}")
                    self.hud.set_status("●  ERROR — CHECK CONSOLE", "#ff8b8b")
