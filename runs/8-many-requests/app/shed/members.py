"""The people who borrow."""
from . import journal, table
from .errors import ShedError

CATEGORIES = ["basic", "plus", "junior"]


def get(store, member_id):
    member = store.find("members", member_id)
    if member is None:
        raise ShedError(f"no member {member_id}")
    return member


def add(store, today, name, category="basic"):
    if category not in CATEGORIES:
        raise ShedError(f"unknown category {category}, use one of {', '.join(CATEGORIES)}")
    if not name.strip():
        raise ShedError("a member needs a name")
    member = {
        "id": store.next_id("members", "M", 3),
        "name": name.strip(),
        "category": category,
        "since": today.isoformat(),
        "blocked": False,
    }
    store.load("members").append(member)
    store.save("members")
    journal.write(store, today, "member added", member["id"])
    return member


def block(store, today, member_id):
    member = get(store, member_id)
    member["blocked"] = True
    store.save("members")
    journal.write(store, today, "member blocked", member_id)
    return member


def open_loans(store, member_id):
    return [loan for loan in store.load("loans") if loan["member"] == member_id and not loan["returned"]]


def listing(store):
    rows = []
    for member in store.load("members"):
        state = "blocked" if member["blocked"] else ""
        rows.append([member["id"], member["name"], member["category"], member["since"], len(open_loans(store, member["id"])), state])
    return table.render(["id", "name", "category", "since", "out", "state"], rows, right=["out"])


def details(store, member_id):
    member = get(store, member_id)
    lines = [f"{member['id']} {member['name']}", f"{member['category']} member since {member['since']}"]
    if member["blocked"]:
        lines.append("blocked")
    for loan in open_loans(store, member_id):
        lines.append(f"has {loan['tool']} until {loan['due']} ({loan['id']})")
    return "\n".join(lines)
