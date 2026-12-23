"""Looks for mistakes in the data files."""
from . import members


def problems(store):
    found = []
    tool_ids = {tool["id"] for tool in store.load("tools")}
    member_ids = {member["id"] for member in store.load("members")}
    for name in ["tools", "members", "loans", "reservations", "repairs"]:
        seen = set()
        for entry in store.load(name):
            if entry["id"] in seen:
                found.append(f"{name}: {entry['id']} is there twice")
            seen.add(entry["id"])
    for member in store.load("members"):
        if member["category"] not in members.CATEGORIES:
            found.append(f"{member['id']}: unknown category {member['category']}")
    out = set()
    for loan in store.load("loans"):
        if loan["tool"] not in tool_ids:
            found.append(f"{loan['id']}: no tool {loan['tool']}")
        if loan["member"] not in member_ids:
            found.append(f"{loan['id']}: no member {loan['member']}")
        if loan["due"] < loan["start"]:
            found.append(f"{loan['id']}: due before the start")
        if not loan["returned"]:
            if loan["tool"] in out:
                found.append(f"{loan['id']}: {loan['tool']} is out twice")
            out.add(loan["tool"])
    for entry in store.load("reservations") + store.load("repairs"):
        if entry["tool"] not in tool_ids:
            found.append(f"{entry['id']}: no tool {entry['tool']}")
    return found


def listing(store):
    found = problems(store)
    return "\n".join(found) if found else "all fine"
