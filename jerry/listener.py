import io
import wave
import collections

import numpy as np
import sounddevice as sd
from groq import Groq
from jerry.config import GROQ_API_KEY, WHISPER_MODEL

class VoiceListener:
    def __init__(self):
        self.client = Groq(api_key=GROQ_API_KEY)
        self.sample_rate = 16000
        self.channels = 1
        self.frame_duration = 30
        self.frame_size = int(self.sample_rate * self.frame_duration / 1000)
        self.silence_duration = 700
        self.silence_frames = int(self.silence_duration / self.frame_duration)
        self.energy_threshold = 500

    def record_until_speech(self):

        print("Listening...")

        audio_frames = []
        ring_buffer = collections.deque(maxlen=10)
        triggered = False
        silence_count = 0

        with sd.RawInputStream(
            samplerate=self.sample_rate,
            blocksize=self.frame_size,
            dtype="int16",
            channels=self.channels
        ) as stream:
            while True:
                data, _ = stream.read(self.frame_size)
                frame = bytes(data)
                audio_data = np.frombuffer(frame, dtype=np.int16)
                volume = np.sqrt(np.mean(audio_data.astype(np.float32) ** 2))
                is_speech = volume > self.energy_threshold

                if not triggered:
                    ring_buffer.append((frame, is_speech))
                    speech_frames = sum(
                        1 for _, speech
                        in ring_buffer
                        if speech
                    )

                    if speech_frames > (len(ring_buffer) * 0.6):
                        triggered = True

                        print("Speech detected...")

                        for buffered_frame, _ in ring_buffer:
                            audio_frames.append(buffered_frame)

                        ring_buffer.clear()
                else:
                    audio_frames.append(frame)

                    if is_speech:
                        silence_count = 0
                    else:
                        silence_count += 1

                    if silence_count >= self.silence_frames:

                        print("Speech ended.")

                        break
        return b"".join(audio_frames)

    def audio_to_wav(self, audio):
        if isinstance(audio, str):
            raise TypeError(f"audio must be str, not {type(audio)}")

        audio = bytes(audio)
        buffer = io.BytesIO()

        with wave.open(buffer, "wb") as wav:
            wav.setnchannels(self.channels)
            wav.setsampwidth(2)
            wav.setframerate(self.sample_rate)
            wav.writeframes(audio)

        buffer.seek(0)
        return buffer

    def transcribe(self, audio):
        wav_file = self.audio_to_wav(audio)

        transcription = self.client.audio.transcriptions.create(
            file=("audio.wav", wav_file.read(), "audio/wav"),
            model=WHISPER_MODEL,
            language="en",
        )
        return transcription.text.strip()

    def listen(self):
        audio = self.record_until_speech()

        if not audio:
            return ""

        text = self.transcribe(audio)

        print(f"You : {text}")

        return text