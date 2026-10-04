from jerry.command import CommandHandler
from jerry.config import WAKE_WORD
from jerry.gemini import GeminiAI
from jerry.listener import VoiceListener
from jerry.memory import JerryMemory
import pyttsx3

class Jerry:
    def __init__(self):
        self.ai = GeminiAI()
        self.listener = VoiceListener()
        self.commands = CommandHandler()
        self.memory = JerryMemory()
        self.speaker = pyttsx3.init()
        voices = self.speaker.getProperty("voices")
        voice_index = 0
        self.speaker.setProperty("voice", voices[voice_index].id)
        self.speaker.setProperty("rate", 165)
        self.speaker.setProperty("volume", 1.0)

    def process(self, message):
        if not message:
            return

        response = self.commands.handle(message)

        if response is None:
            relevant_memories = self.memory.search(message)

            if relevant_memories:
                memory_context = "\n".join(
                    f"{key}: {value}"
                    for key, value in relevant_memories.items()
                )

                message = (
                    "Relevant memories about the user:\n"
                    f"{memory_context}\n\n"
                    "User request:\n"
                    f"{message}"
                )

            response = self.ai.ask(message)

        print()
        print(f"Jerry: {response}")
        print()
        self.speaker.say(response)
        self.speaker.runAndWait()

    def extract_command(self, text):
        if not text:
            return None

        text = text.strip()
        lower_text = text.lower()
        wake_word = WAKE_WORD.lower()

        if wake_word not in lower_text:
            return None

        start = lower_text.find(wake_word)
        command = text[start + len(wake_word):]
        command = command.strip(" ,.!?;:-")
        return command

    def run_voice(self):
        print("================================")
        print("        JERRY AI ASSISTANT")
        print("================================")
        print()
        print("Always listening for \"Jerry\"...")
        print("Press Ctrl+C to stop.")
        print()

        while True:
            try:
                text = self.listener.listen()
                command = self.extract_command(text)

                if command is None:
                    print("Wake word not detected.")
                    continue

                if not command:
                    print("Jerry detected. Waiting for command...")
                    command_audio = self.listener.listen()

                    if not command:
                        print("No command detected.")
                        continue

                print(f"Command: {command}")
                self.process(command)
            except KeyboardInterrupt:
                print("\nJerry shutting down...")
                break
            except Exception as error:
                print(f"\nError: {error}\n")