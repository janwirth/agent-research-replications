"""What a member pays at the end."""
from datetime import date

from . import members, tools


def days_late(loan, day):
    """Days after the due day."""
    due = date.fromisoformat(loan["due"])
    if day < due:
        return 0
    return (day - due).days + 1


def late_fee(loan, member, day, config):
    late = days_late(loan, day)
    amount = late * config["fees"]["per_day"]
    return amount


def damage_fee(tool, config):
    return tool["price"] * config["fees"]["damage_share"] // 100


def fee_today(store, loan, today, config):
    """The late fee of an open loan as of today, or the one that was paid."""
    if loan["returned"]:
        return loan["late_fee"]
    return late_fee(loan, members.get(store, loan["member"]), today, config)


def total(store, loan, today, config):
    return fee_today(store, loan, today, config) + loan["damage_fee"]


def describe(store, loan, today, config):
    from . import money

    tool = tools.get(store, loan["tool"])
    lines = [f"{loan['id']} {tool['name']}, due {loan['due']}"]
    lines.append(f"late fee {money.show(fee_today(store, loan, today, config))}")
    if loan["damage_fee"]:
        lines.append(f"damage {money.show(loan['damage_fee'])}")
    lines.append(f"total {money.show(total(store, loan, today, config))}")
    return "\n".join(lines)
