"""Lend, take back, renew."""
from datetime import date

from . import dates, fees, journal, members, pricing, reservations, table, tools
from .errors import ShedError


def get(store, loan_id):
    loan = store.find("loans", loan_id)
    if loan is None:
        raise ShedError(f"no loan {loan_id}")
    return loan


def checkout(store, today, tool_id, member_id, config):
    """Lend a tool. Returns the loan and the deposit in cents."""
    tool = tools.get(store, tool_id)
    member = members.get(store, member_id)
    if tool["retired"]:
        raise ShedError(f"{tool_id} is retired")
    if tools.is_out(store, tool_id):
        raise ShedError(f"{tool_id} is already out")
    if member["blocked"]:
        raise ShedError(f"{member_id} is blocked")
    if tool["dangerous"] and member["category"] == "junior":
        raise ShedError(f"{tool_id} is not for junior members")
    holder = reservations.holder(store, tool_id, today)
    if holder and holder != member_id:
        raise ShedError(f"{tool_id} is reserved for {holder}")
    due = dates.next_open_day(dates.add_days(today, config["loan"]["days"]), config)
    loan = {
        "id": store.next_id("loans", "L", 4),
        "tool": tool_id,
        "member": member_id,
        "start": today.isoformat(),
        "due": due.isoformat(),
        "returned": None,
        "renewals": 0,
        "late_fee": 0,
        "damage_fee": 0,
    }
    store.load("loans").append(loan)
    store.save("loans")
    journal.write(store, today, "loan out", loan["id"], tool_id, member_id)
    return loan, pricing.deposit(tool, member, config)


def take_back(store, today, loan_id, config, damaged=False):
    loan = get(store, loan_id)
    if loan["returned"]:
        raise ShedError(f"{loan_id} is already back since {loan['returned']}")
    loan["late_fee"] = fees.late_fee(loan, members.get(store, loan["member"]), today, config)
    if damaged:
        loan["damage_fee"] = fees.damage_fee(tools.get(store, loan["tool"]), config)
    loan["returned"] = today.isoformat()
    store.save("loans")
    journal.write(store, today, "loan back", loan_id)
    return loan


def renew(store, today, loan_id, config):
    loan = get(store, loan_id)
    if loan["returned"]:
        raise ShedError(f"{loan_id} is already back")
    if loan["renewals"] >= config["loan"]["max_renewals"]:
        raise ShedError(f"{loan_id} was renewed {loan['renewals']} times, that is the limit")
    if date.fromisoformat(loan["due"]) < today:
        raise ShedError(f"{loan_id} is late, bring the tool back first")
    if reservations.waiting(store, loan["tool"], loan["member"], today):
        raise ShedError(f"{loan['tool']} is reserved for someone else")
    due = dates.next_open_day(dates.add_days(today, config["loan"]["days"]), config)
    loan["due"] = due.isoformat()
    loan["renewals"] += 1
    store.save("loans")
    journal.write(store, today, "loan renewed", loan_id)
    return loan


def open_loans(store):
    """Open loans, the one that is due first on top."""
    return sorted((loan for loan in store.load("loans") if not loan["returned"]), key=lambda loan: (loan["due"], loan["id"]))


def listing(store):
    rows = [[loan["id"], loan["tool"], loan["member"], loan["start"], loan["due"], loan["renewals"]] for loan in open_loans(store)]
    return table.render(["id", "tool", "member", "start", "due", "renewed"], rows, right=["renewed"])
