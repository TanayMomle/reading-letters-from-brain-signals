"""The recording days, split into practice days and closed days (see pass_marks.md)."""
from datetime import datetime

PRACTICE_DAYS = [
    "t5.2019.05.08",
    "t5.2019.11.25",
    "t5.2019.12.09",
    "t5.2019.12.11",
    "t5.2019.12.18",
    "t5.2019.12.20",
    "t5.2020.01.06",
]
CLOSED_DAYS = ["t5.2020.01.08", "t5.2020.01.13", "t5.2020.01.15"]

# the only days on which settings and models are chosen (see pass_marks.md)
CHOICE_DAYS = ["t5.2019.11.25", "t5.2019.12.09", "t5.2019.12.11", "t5.2019.12.18", "t5.2019.12.20"]

# the only days on which the choices from day to day are made
DECEMBER_DAYS = ["t5.2019.12.09", "t5.2019.12.11", "t5.2019.12.18", "t5.2019.12.20"]


def days_between(first, second):
    """the number of days from one recording day to another, from names like t5.2019.05.08"""
    return (_date(second) - _date(first)).days


def _date(day):
    return datetime.strptime(day, "t5.%Y.%m.%d")
