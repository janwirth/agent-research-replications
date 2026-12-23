"""Keep a tool for a member on a day."""
from datetime import date

from . import dates, journal, members, table, tools
from .errors import ShedError

HOLD_DAYS = 3


def holder(store, tool_id, today):
    """The member for whom the tool is kept right now, or None."""
    for entry in store.load("reservations"):
        days = (date.fromisoformat(entry["day"]) - today).days
        if entry["tool"] == tool_id and 0 <= days <= HOLD_DAYS:
            return entry["member"]
    return None


def waiting(store, tool_id, member_id, today):
    """True when another member has a reservation from today on."""
    return any(
        entry["tool"] == tool_id and entry["member"] != member_id and date.fromisoformat(entry["day"]) >= today
        for entry in store.load("reservations")
    )


def add(store, today, tool_id, member_id, day, config):
    tools.get(store, tool_id)
    members.get(store, member_id)
    if day < today:
        raise ShedError("that day is over")
    if not dates.is_open(day, config):
        raise ShedError(f"the shed is closed on {day.isoformat()}")
    for entry in store.load("reservations"):
        if entry["tool"] == tool_id and entry["day"] == day.isoformat():
            raise ShedError(f"{tool_id} is already reserved on that day")
    entry = {"id": store.next_id("reservations", "V", 3), "tool": tool_id, "member": member_id, "day": day.isoformat()}
    store.load("reservations").append(entry)
    store.save("reservations")
    journal.write(store, today, "reserved", entry["id"])
    return entry


def cancel(store, today, entry_id):
    entry = store.find("reservations", entry_id)
    if entry is None:
        raise ShedError(f"no reservation {entry_id}")
    store.load("reservations").remove(entry)
    store.save("reservations")
    journal.write(store, today, "reservation cancelled", entry_id)


def listing(store):
    entries = store.load("reservations")
    if not entries:
        return "no reservations"
    return table.render(["id", "tool", "member", "day"], [[e["id"], e["tool"], e["member"], e["day"]] for e in entries])
