"""The tools of the shed."""
from . import journal, money, table
from .errors import ShedError

NAME_WIDTH = 24


def get(store, tool_id):
    for tool in store.load("tools"):
        if tool["id"] == tool_id:
            return tool
    raise KeyError(tool_id)


def add(store, today, name, price, shelf, notes="", dangerous=False):
    if not name.strip():
        raise ShedError("a tool needs a name")
    if price <= 0:
        raise ShedError("the price must be more than 0")
    tool = {
        "id": store.next_id("tools", "T", 3),
        "name": name.strip(),
        "price": price,
        "shelf": shelf,
        "notes": notes,
        "dangerous": dangerous,
        "retired": False,
    }
    store.load("tools").append(tool)
    store.save("tools")
    journal.write(store, today, "tool added", tool["id"])
    return tool


def retire(store, today, tool_id):
    tool = get(store, tool_id)
    if any(loan["tool"] == tool_id and not loan["returned"] for loan in store.load("loans")):
        raise ShedError(f"{tool_id} is still out")
    tool["retired"] = True
    store.save("tools")
    journal.write(store, today, "tool retired", tool_id)
    return tool


def active(store):
    return [tool for tool in store.load("tools") if not tool["retired"]]


def is_out(store, tool_id):
    return any(loan["tool"] == tool_id and not loan["returned"] for loan in store.load("loans"))


def listing(store, everything=False):
    chosen = store.load("tools") if everything else active(store)
    rows = []
    for tool in chosen:
        state = "retired" if tool["retired"] else "out" if is_out(store, tool["id"]) else "in"
        rows.append([tool["id"], table.cut(tool["name"], NAME_WIDTH), tool["shelf"], money.show(tool["price"]), state])
    return table.render(["id", "name", "shelf", "price", "state"], rows, right=["price"])


def details(store, tool_id):
    tool = get(store, tool_id)
    lines = [
        f"{tool['id']} {tool['name']}",
        f"shelf {tool['shelf']}, price {money.show(tool['price'])}",
    ]
    if tool["dangerous"]:
        lines.append("dangerous: not for junior members")
    if tool["notes"]:
        lines.append(f"notes: {tool['notes']}")
    past = [loan for loan in store.load("loans") if loan["tool"] == tool_id]
    lines.append(f"lent {len(past)} times")
    for loan in past:
        if not loan["returned"]:
            lines.append(f"out with {loan['member']}, due {loan['due']}")
    return "\n".join(lines)
