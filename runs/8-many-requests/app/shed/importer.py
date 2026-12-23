"""Read tools from a CSV file."""
import csv
from pathlib import Path

from . import journal, money
from .errors import ShedError

NEEDED = ["name", "price", "shelf"]


def import_tools(store, today, path):
    path = Path(path)
    if not path.exists():
        raise ShedError(f"no file {path}")
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        return []
    missing = [name for name in NEEDED if name not in rows[0]]
    if missing:
        raise ShedError(f"the file has no column {', '.join(missing)}")
    added = []
    for row in rows:
        tool = {
            "id": store.next_id("tools", "T", 3),
            "name": row["name"].strip(),
            "price": money.read(row["price"]),
            "shelf": row["shelf"].strip(),
            "notes": (row.get("notes") or "").strip(),
            "dangerous": False,
            "retired": False,
        }
        store.load("tools").append(tool)
        added.append(tool)
    store.save("tools")
    journal.write(store, today, "tools imported", *[tool["id"] for tool in added])
    return added
