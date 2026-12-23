"""Loans that are late."""
from datetime import date

from . import loans, members, table, tools


def late_loans(store, today):
    return [loan for loan in loans.open_loans(store) if date.fromisoformat(loan["due"]) < today]


def listing(store, today):
    rows = []
    for loan in late_loans(store, today):
        days = (today - date.fromisoformat(loan["due"])).days
        rows.append([loan["id"], tools.get(store, loan["tool"])["name"], members.get(store, loan["member"])["name"], loan["due"], days])
    if not rows:
        return "nothing is late"
    return table.render(["loan", "tool", "member", "due", "days"], rows, right=["days"])
