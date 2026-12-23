"""A small shed in a temporary folder."""
import copy
import json
import tempfile
from datetime import date

from shed.config import DEFAULTS
from shed.store import Store

TODAY = date(2026, 3, 3)


def settings():
    return copy.deepcopy(DEFAULTS)


def tool(number, name="Drill", price=10000, **more):
    return {"id": f"T{number:03d}", "name": name, "price": price, "shelf": "A1", "notes": "", "dangerous": False, "retired": False, **more}


def member(number, name="Ida Holm", category="plus", **more):
    return {"id": f"M{number:03d}", "name": name, "category": category, "since": "2025-01-07", "blocked": False, **more}


def store(**files):
    folder = tempfile.mkdtemp()
    made = Store(folder)
    for name, entries in files.items():
        with open(made.path(name), "w", encoding="utf-8") as f:
            json.dump(entries, f)
    return made
