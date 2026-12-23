"""Days as datetime.date, and the opening days of the shed."""
from datetime import date, timedelta

from .errors import ShedError

NAMES = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]


def parse(text):
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise ShedError(f"not a date: {text} (use 2026-03-31)") from None


def is_open(day, config):
    library = config["library"]
    if day.isoformat() in library["holidays"]:
        return False
    return NAMES[day.weekday()] in library["open_days"]


def next_open_day(day, config):
    """The day itself when the shed is open, else the first open day after it."""
    if not config["library"]["open_days"]:
        return day
    while not is_open(day, config):
        day += timedelta(days=1)
    return day


def month_of(day_text):
    return day_text[:7]


def add_days(day, days):
    return day + timedelta(days=days)
