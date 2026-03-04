from datetime import date, timedelta


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> date:
    """Return the nth occurrence of weekday (0=Mon…6=Sun) in the given month."""
    first = date(year, month, 1)
    delta = (weekday - first.weekday()) % 7
    return first + timedelta(days=delta + (n - 1) * 7)


def _last_weekday(year: int, month: int, weekday: int) -> date:
    """Return the last occurrence of weekday in the given month."""
    if month == 12:
        last = date(year + 1, 1, 1) - timedelta(days=1)
    else:
        last = date(year, month + 1, 1) - timedelta(days=1)
    delta = (last.weekday() - weekday) % 7
    return last - timedelta(days=delta)


def get_federal_holidays(year: int) -> list[tuple[date, str]]:
    """Return a list of (date, name) for the 11 US federal holidays."""
    return [
        (date(year, 1, 1),               "New Year's Day"),
        (_nth_weekday(year, 1, 0, 3),    "Martin Luther King Jr. Day"),
        (_nth_weekday(year, 2, 0, 3),    "Presidents' Day"),
        (_last_weekday(year, 5, 0),      "Memorial Day"),
        (date(year, 6, 19),              "Juneteenth"),
        (date(year, 7, 4),               "Independence Day"),
        (_nth_weekday(year, 9, 0, 1),    "Labor Day"),
        (_nth_weekday(year, 10, 0, 2),   "Columbus Day"),
        (date(year, 11, 11),             "Veterans Day"),
        (_nth_weekday(year, 11, 3, 4),   "Thanksgiving Day"),
        (date(year, 12, 25),             "Christmas Day"),
    ]
