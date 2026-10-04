import json
import os

class JerryMemory:
    def __init__(self):
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        self.file = os.path.join(BASE_DIR, "jerry_memory.json")
        self.data = self.load()

    def load(self):
        if not os.path.exists(self.file):
            return {}

        try:
            with open(self.file, "r", encoding="utf-8") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            return {}

    def save(self):
        with open(self.file, "w", encoding="utf-8") as file:
            json.dump(self.data, file, indent=4)

    def remember(self, key, value):
        self.data[key] = value
        self.save()

    def recall(self, key):
        return self.data.get(key)

    def forget(self, key):
        if key in self.data:
            del self.data[key]
            self.save()
            return True

        return False

    def search(self, query):
        query_words = set(query.lower().split())
        results = {}

        for key, value in self.data.items():
            memory_words = set(f"{key} {value}".lower().split())

            if query_words & memory_words:
                results[key] = value

        return results