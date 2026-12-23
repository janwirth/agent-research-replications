"""Reports for the yearly meeting and for the desk."""
from collections import Counter

from . import dates, money, table, tools


def inventory(store):
    """Tools and their value for each shelf row."""
    count, value = Counter(), Counter()
    for tool in store.load("tools"):
        row = tool["shelf"][0]
        count[row] += 1
        value[row] += tool["price"]
    rows = [[row, count[row], money.show(value[row])] for row in sorted(count)]
    rows.append(["all", sum(count.values()), money.show(sum(value.values()))])
    return table.render(["shelf", "tools", "value"], rows, right=["tools", "value"])


def month(store, wanted):
    """What happened in one month, for example 2026-02."""
    started = [loan for loan in store.load("loans") if dates.month_of(loan["start"]) == wanted]
    returned = [loan for loan in store.load("loans") if loan["returned"] and dates.month_of(loan["returned"]) == wanted]
    people = {loan["member"] for loan in started}
    late = [loan for loan in returned if loan["late_fee"]]
    lines = [
        f"month {wanted}",
        f"loans {len(started)}",
        f"members {len(people)}",
        f"loans for each member {len(started) / len(people):.1f}",
        f"came back late {len(late)} of {len(returned)}",
        f"late fees {money.show(sum(loan['late_fee'] for loan in returned))}",
    ]
    return "\n".join(lines)


def top(store, n):
    """The tools that go out most."""
    count = Counter(loan["tool"] for loan in store.load("loans"))
    if not count:
        return "no loans yet"
    order = sorted(count.items(), key=lambda pair: (-pair[1], pair[0]))
    rows = [[place, tool_id, tools.get(store, tool_id)["name"], times] for place, (tool_id, times) in enumerate(order, 1) if place < n]
    return table.render(["place", "tool", "name", "loans"], rows, right=["place", "loans"])


def income(store):
    """Late fees and damage fees for each month."""
    late, damage = Counter(), Counter()
    for loan in store.load("loans"):
        if loan["returned"]:
            late[dates.month_of(loan["returned"])] += loan["late_fee"]
            damage[dates.month_of(loan["returned"])] += loan["damage_fee"]
    rows = [[m, money.show(late[m]), money.show(damage[m]), money.show(late[m] + damage[m])] for m in sorted(late)]
    return table.render(["month", "late", "damage", "sum"], rows, right=["late", "damage", "sum"])
