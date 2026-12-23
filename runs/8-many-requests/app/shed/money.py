"""Money is a whole number of cents. Only this module turns it into text and back."""
from .errors import ShedError


def show(cents):
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}EUR {cents // 100}.{cents % 100:02d}"


def plain(cents):
    """For CSV files: no currency."""
    return f"{cents / 100:.2f}"


def read(text):
    try:
        return round(float(text.strip()) * 100)
    except ValueError:
        raise ShedError(f"not an amount: {text}") from None
