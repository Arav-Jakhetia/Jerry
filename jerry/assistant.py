from jerry.command import CommandHandler
from jerry.config import WAKE_WORD
from jerry.gemini import GeminiAI
from jerry.listener import VoiceListener
from jerry.memory import JerryMemory
from jerry.voice_profiles import VoiceProfiles
import pyttsx3
import re


class Jerry:
    def __init__(self, hud=None):
        self.hud = hud
        self.ai = GeminiAI()
        self.listener = VoiceListener()
        self.commands = CommandHandler(self.ai)
        self.memory = JerryMemory()
        self.voice_profiles = VoiceProfiles()
        self.active_voice_name = None
        self.current_voice_embedding = None
        self.speaker = pyttsx3.init()
        voices = self.speaker.getProperty("voices")
        if voices:
            self.speaker.setProperty("voice", voices[0].id)
        self.speaker.setProperty("rate", 165)
        self.speaker.setProperty("volume", 1.0)
        self.voices = voices or []
        self.current_language = "en"

    def process(self, message, speak=True):
        if not message:
            return

        enrollment = re.match(r"^(?:please\\s+)?(?:remember|save|register)\\s+my\\s+voice\\s+as\\s+([\\w -]{1,40})[.!?]*$", message.strip(), re.IGNORECASE)
        if enrollment:
            if self.current_voice_embedding is None:
                response = "I need a live voice sample to create your profile. Say 'Jerry', then 'remember my voice as' followed by your name."
            else:
                name = enrollment.group(1).strip()
                try:
                    self.voice_profiles.enroll(name, self.current_voice_embedding)
                    self.active_voice_name = name
                    response = f"Voice profile saved for {name}. I'll try to recognize you next time."
                except Exception as error:
                    response = f"I couldn't save that voice profile: {error}"
            return self._deliver(response, speak)

        if re.match(r"^(?:who am i|who is speaking|identify me)[.!?]*$", message.strip(), re.IGNORECASE):
            if self.active_voice_name:
                response = f"You are {self.active_voice_name}."
            elif self.current_voice_embedding is None:
                response = "I can identify enrolled speakers when you ask by voice. Please say 'Jerry' first."
            else:
                try:
                    match = self.voice_profiles.identify(self.current_voice_embedding)
                    if match:
                        self.active_voice_name = match
                        response = f"You are {match}."
                    else:
                        response = "I don't recognize this voice yet. Say 'Jerry, remember my voice as' followed by your name to create a profile."
                except Exception as error:
                    response = f"Voice recognition isn't available: {error}"
            return self._deliver(response, speak)

        language_match = re.match(r"^(?:please\\s+)?(?:switch|change)\\s+(?:to\\s+)?(english|hindi|spanish|french|german|italian|portuguese|japanese|korean|chinese|arabic)\\s*(?:language)?[.!?]*$", message.strip(), re.IGNORECASE)
        if language_match:
            language = language_match.group(1).lower()
            language_codes = {"english": "en", "hindi": "hi", "spanish": "es", "french": "fr", "german": "de", "italian": "it", "portuguese": "pt", "japanese": "ja", "korean": "ko", "chinese": "zh", "arabic": "ar"}
            self.current_language = language_codes[language]
            self.listener.set_language(self.current_language)
            self._select_speech_voice(self.current_language)
            response = f"Language changed to {language.title()}. You can speak to me in that language now."
            return self._deliver(response, speak)

        if self.hud:
            self.hud.set_status("●  THINKING", "#65d8ff")

        response = self.commands.handle(message)
        if response is None:
            relevant_memories = self.memory.search(message)
            if relevant_memories:
                memory_context = "\\n".join(
                    f"{key}: {value}" for key, value in relevant_memories.items()
                )
                message = (
                    "Relevant memories about the user:\\n"
                    f"{memory_context}\\n\\nUser request:\\n{message}"
                )
            response = self.ai.ask(message)

        return self._deliver(str(response or "I couldn't generate a response."), speak)

    def _deliver(self, response, speak):
        if self.hud:
            self.hud.add_message("Jerry", response)
            self.hud.set_status("●  READY  —  Say “Jerry” or type below")
        if speak:
            self.speaker.say(response)
            self.speaker.runAndWait()
        return response

    def _select_speech_voice(self, language_code):
        """Select a matching installed Windows TTS voice when available."""
        for voice in self.voices:
            languages = getattr(voice, "languages", []) or []
            for item in languages:
                if isinstance(item, bytes):
                    item = item.decode("utf-8", errors="ignore")
                normalized = str(item).lower().replace("_", "-")
                if normalized.startswith(language_code):
                    self.speaker.setProperty("voice", voice.id)
                    return True
        return False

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
        try:
            self.current_voice_embedding = None
            self.process(message, speak=False)
        except Exception as error:
            if self.hud:
                self.hud.add_message("Jerry", f"Sorry, something went wrong: {error}")
                self.hud.set_status("●  ERROR", "#ff8b8b")

    def run_voice(self):
        while True:
            try:
                wake_audio = self.listener.record_until_speech()
                text = self.listener.transcribe(wake_audio) if wake_audio else ""
                command = self.extract_command(text)
                if command is None:
                    continue

                if not command:
                    if self.hud:
                        self.hud.set_status("●  LISTENING FOR COMMAND", "#65d8ff")
                    command_audio = self.listener.record_until_speech()
                    command = self.listener.transcribe(command_audio).strip() if command_audio else ""
                else:
                    command_audio = wake_audio

                if not command:
                    if self.hud:
                        self.hud.set_status("●  READY")
                    continue

                self.current_voice_embedding = None
                self.active_voice_name = None
                if command_audio:
                    try:
                        self.current_voice_embedding = self.voice_profiles.embed(command_audio, self.listener.sample_rate)
                        self.active_voice_name = self.voice_profiles.identify(self.current_voice_embedding)
                    except Exception:
                        # Voice recognition is optional; wake-word and command flow remain usable.
                        self.current_voice_embedding = None

                if self.hud:
                    self.hud.add_message("You", command)
                self.process(command, speak=True)
            except KeyboardInterrupt:
                break
            except Exception as error:
                if self.hud:
                    self.hud.add_message("Jerry", f"Sorry, something went wrong: {error}")
                    self.hud.set_status("●  ERROR", "#ff8b8b")
