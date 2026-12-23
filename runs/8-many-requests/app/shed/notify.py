"""Reminders. The program prints them, the desk sends them by mail."""
from datetime import date

from . import loans, members

ADDRESS = "12 Harbour Lane"


def reminder(loan, member, tool, config):
    lines = [
        f"To: {member['name']}",
        "",
        f"Please bring back {tool['id']} by {loan['due']}.",
        f"You find us at {ADDRESS}.",
        "",
        "Regards",
        config["library"]["name"],
    ]
    return "\n".join(lines)


def due_soon(store, today, config):
    """Loans that are due in exactly the set number of days."""
    before = config["remind"]["days_before"]
    return [loan for loan in loans.open_loans(store) if (date.fromisoformat(loan["due"]) - today).days == before]


def reminders(store, today, config):
    from . import tools

    texts = []
    for loan in due_soon(store, today, config):
        texts.append(reminder(loan, members.get(store, loan["member"]), tools.get(store, loan["tool"]), config))
    return "\n\n=====\n\n".join(texts) if texts else "no reminders today"
