"""Reads and writes the data files."""
import json
import os
from pathlib import Path

FILES = ["tools", "members", "loans", "reservations", "repairs"]


class Store:
    def __init__(self, folder="data"):
        self.folder = Path(folder)
        self._cache = {}

    def path(self, name):
        return self.folder / f"{name}.json"

    def load(self, name):
        if name not in self._cache:
            path = self.path(name)
            self._cache[name] = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
        return self._cache[name]

    def save(self, name):
        path = self.path(name)
        temporary = path.with_suffix(".tmp")
        text = json.dumps(self._cache[name], indent=1, ensure_ascii=False)
        temporary.write_text(text + "\n", encoding="utf-8")
        os.replace(temporary, path)

    def find(self, name, key):
        """The entry with this id, or None."""
        for entry in self.load(name):
            if entry["id"] == key:
                return entry
        return None

    def next_id(self, name, letter, width):
        numbers = [int(entry["id"][1:]) for entry in self.load(name)]
        return f"{letter}{max(numbers, default=0) + 1:0{width}d}"
