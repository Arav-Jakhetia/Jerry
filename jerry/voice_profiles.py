"""Local speaker enrollment and matching using Resemblyzer voice embeddings."""
import json
import os
import re

import numpy as np


class VoiceProfiles:
    """Stores speaker embeddings locally; raw microphone recordings are not retained."""

    MATCH_THRESHOLD = 0.72

    def __init__(self, profile_path=None):
        self.profile_path = profile_path or os.path.join(
            os.path.dirname(__file__), "voice_profiles.json"
        )
        self._encoder = None

    def _get_encoder(self):
        if self._encoder is None:
            try:
                from resemblyzer import VoiceEncoder
            except ImportError as error:
                raise RuntimeError(
                    "Install voice recognition support with: "
                    "python -m pip install resemblyzer"
                ) from error
            self._encoder = VoiceEncoder()
        return self._encoder

    def embed(self, audio_bytes, sample_rate=16000):
        """Create a normalized speaker embedding from 16-bit mono PCM audio."""
        from resemblyzer import preprocess_wav

        audio = np.frombuffer(audio_bytes, dtype=np.int16).astype(np.float32) / 32768.0
        if audio.size < sample_rate:
            raise ValueError("Please provide at least one second of clear speech.")
        wav = preprocess_wav(audio, source_sr=sample_rate)
        if wav.size == 0:
            raise ValueError("No usable speech was detected in that recording.")
        embedding = np.asarray(self._get_encoder().embed_utterance(wav), dtype=np.float32)
        norm = np.linalg.norm(embedding)
        if norm == 0:
            raise ValueError("The voice sample could not be analyzed.")
        return (embedding / norm).tolist()

    def enroll(self, name, embedding):
        name = re.sub(r"\\s+", " ", name).strip()
        if not name or len(name) > 40 or any(ord(char) < 32 for char in name):
            raise ValueError("Use a profile name between 1 and 40 characters.")
        profiles = self._load()
        profiles[name.casefold()] = {
            "name": name,
            "embedding": self._normalize(embedding).tolist(),
        }
        directory = os.path.dirname(self.profile_path)
        if directory:
            os.makedirs(directory, exist_ok=True)
        temporary_path = self.profile_path + ".tmp"
        with open(temporary_path, "w", encoding="utf-8") as file:
            json.dump(profiles, file, indent=2)
        os.replace(temporary_path, self.profile_path)

    def identify(self, embedding):
        profiles = self._load()
        if not profiles:
            return None
        sample = self._normalize(embedding)
        best_name, best_score = None, -1.0
        for profile in profiles.values():
            saved = self._normalize(profile["embedding"])
            score = float(np.dot(sample, saved))
            if score > best_score:
                best_name, best_score = profile["name"], score
        return best_name if best_score >= self.MATCH_THRESHOLD else None

    def _load(self):
        if not os.path.isfile(self.profile_path):
            return {}
        with open(self.profile_path, "r", encoding="utf-8") as file:
            data = json.load(file)
        return data if isinstance(data, dict) else {}

    @staticmethod
    def _normalize(embedding):
        vector = np.asarray(embedding, dtype=np.float32)
        norm = np.linalg.norm(vector)
        if vector.ndim != 1 or norm == 0:
            raise ValueError("Invalid voice embedding.")
        return vector / norm
