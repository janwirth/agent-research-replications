"""A few numbers about the shed."""
from . import tools


def average_length(store):
    from datetime import date

    lengths = [
        (date.fromisoformat(loan["returned"]) - date.fromisoformat(loan["start"])).days
        for loan in store.load("loans")
        if loan["returned"]
    ]
    return sum(lengths) / len(lengths) if lengths else 0


def summary(store):
    loans = store.load("loans")
    lines = [
        f"tools {len(tools.active(store))}",
        f"members {len(store.load('members'))}",
        f"loans {len(loans)}",
        f"open loans {sum(not loan['returned'] for loan in loans)}",
        f"average length {average_length(store):.1f} days",
    ]
    return "\n".join(lines)
