"""Deterministic coverage grids for the two collection units."""
from datetime import date, timedelta
from itertools import islice
from random import Random

DAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
MONTHS = ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec")
FREQUENCIES = ("weekly", "even-weeks", "odd-weeks", "every-n-weeks", "every-n-days", "monthly", "annual")
MONTH_DAYS = ("01/01", "02/28", "02/29", "03/31", "04/30", "04/31", "06/15", "12/25", "12/31", "13/01", "00/10",
              "1/5", "ab/cd", "")
COUNT = 1280


def pick_days(rng):
    return rng.sample(DAYS, rng.randint(1, 4)) if rng.random() < 0.7 else [rng.choice(DAYS)]


def schedule_cases():
    rng = Random(801)
    index = 0
    while True:
        frequency = FREQUENCIES[index % len(FREQUENCIES)]
        index += 1
        case = {"unit": "schedule", "frequency": frequency}
        if frequency in ("weekly", "even-weeks", "odd-weeks", "every-n-weeks", "monthly"):
            case["days"] = pick_days(rng) if frequency != "monthly" else [rng.choice(DAYS)]
        if frequency == "every-n-weeks":
            case["period"] = rng.randint(1, 5)
            case["firstWeek"] = rng.randint(1, 6)
        if frequency == "every-n-days":
            if rng.random() > 0.08:
                case["period"] = rng.choice((1, 2, 3, 7, 10, 14, 30))
            if rng.random() > 0.08:
                case["firstDate"] = (date(2026, 1, 1) + timedelta(rng.randint(-400, 400))).isoformat()
        if frequency == "monthly":
            case["forceWeek"] = rng.random() < 0.4
            # Upstream never terminates when week 1 of a forced week number starts in the previous month
            # (the candidate lies before the day searched from), so forced week numbers start at 2.
            case["orders"] = rng.sample(range(2 if case["forceWeek"] else 1, 6), rng.randint(1, 3))
            case["period"] = rng.choice((1, 1, 2, 3, 4, 6, 12))
        if frequency == "annual":
            case["date"] = rng.choice(MONTH_DAYS) if rng.random() < 0.3 else f"{rng.randint(1, 12):02d}/{rng.randint(1, 28):02d}"
        if rng.random() < 0.5:
            case["firstMonth"] = rng.choice(MONTHS)
        if rng.random() < 0.5:
            case["lastMonth"] = rng.choice(MONTHS)
        start = date(2024, 1, 1) + timedelta(rng.randint(0, 1800))
        if frequency == "annual" and case["date"][:2].isdigit() and case["date"][2:3] == "/" and rng.random() < 0.3:
            month, day = int(case["date"][:2]), int(case["date"][3:])
            if month in range(1, 13) and day in range(1, 29):
                start = date(start.year, month, day)  # searching from the collection day itself
        case["from"] = start.isoformat()
        case["to"] = (start + timedelta(rng.randint(0, 420))).isoformat()
        if frequency == "annual" and (index - 1) % 28 == 6:  # Feb 29 over a leap year: never schedules upstream
            case["date"], case["from"], case["to"] = "02/29", "2024-01-15", "2024-12-31"
        yield case


def next_cases():
    rng = Random(802)
    while True:
        today = date(2026, 1, 1) + timedelta(rng.randint(0, 700))
        listed = {today + timedelta(rng.randint(-10, 40)) for _ in range(rng.randint(0, 6))}
        if rng.random() < 0.6:
            listed.add(today)
        dates = sorted(listed) if rng.random() < 0.8 else list(listed)
        case = {"unit": "next", "frequency": "annual", "date": "01/01", "today": today.isoformat(),
                "dates": [d.isoformat() for d in dates], "nowSec": rng.choice((0, 3599, 28800, 43200, 86399, rng.randint(0, 86399)))}
        if rng.random() < 0.5:
            case["expireAfter"] = rng.choice(("00:00:00", "08:00:00", "12:30:15", "23:59:59", "06:00:00"))
        if rng.random() < 0.5:
            case["lastCollection"] = {"date": rng.choice((today, today - timedelta(1), today + timedelta(1))).isoformat(),
                                      "sec": rng.choice((0, 28800, 43200, 86399, rng.randint(0, 86399)))}
        yield case


def cases(unit, count=COUNT):
    return islice({"schedule": schedule_cases, "next": next_cases}[unit](), count)
