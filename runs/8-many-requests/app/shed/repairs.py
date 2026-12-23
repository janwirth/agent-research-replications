"""Broken tools and what the repair costs."""
from . import journal, money, table, tools
from .errors import ShedError


def add(store, today, tool_id, what, cost):
    tools.get(store, tool_id)
    entry = {
        "id": store.next_id("repairs", "R", 3),
        "tool": tool_id,
        "what": what,
        "cost": cost,
        "opened": today.isoformat(),
        "closed": None,
    }
    store.load("repairs").append(entry)
    store.save("repairs")
    journal.write(store, today, "repair opened", entry["id"], tool_id)
    return entry


def done(store, today, repair_id):
    entry = store.find("repairs", repair_id)
    if entry is None:
        raise ShedError(f"no repair {repair_id}")
    if entry["closed"]:
        raise ShedError(f"{repair_id} is already closed")
    entry["closed"] = today.isoformat()
    store.save("repairs")
    journal.write(store, today, "repair closed", repair_id)
    return entry


def open_repairs(store):
    return [entry for entry in store.load("repairs") if not entry["closed"]]


def listing(store):
    entries = open_repairs(store)
    if not entries:
        return "no open repairs"
    rows = [[e["id"], e["tool"], e["what"], money.show(e["cost"]), e["opened"]] for e in entries]
    return table.render(["id", "tool", "what", "cost", "opened"], rows, right=["cost"])
