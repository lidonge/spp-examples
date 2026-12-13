"""Deterministic coverage grids for the three units: day counts, schedules and fixed rate bonds."""
from datetime import date, timedelta
from random import Random

COUNT = 1280
COUNTERS = ("ACT360", "ACT365F", "ACT_ISDA", "ACT_AFB", "T_USA", "T_BOND", "T_EURO", "T_ITALIAN", "T_NASD", "T_ISDA", "T_GERMAN")
CONVENTIONS = ("UNADJUSTED", "FOLLOWING", "MODIFIED_FOLLOWING", "PRECEDING", "MODIFIED_PRECEDING")
RULES = ("BACKWARD", "FORWARD", "ZERO")
TENORS = (0, 1, 2, 3, 4, 6, 6, 12, 12, 3, 1)


def pick_date(rng, low=date(2016, 1, 1), span=3800):
    day = low + timedelta(rng.randint(0, span))
    if rng.random() < 0.35:  # month ends, leap days and the days around them
        year, month = day.year, day.month
        nxt = date(year + (month == 12), month % 12 + 1, 1)
        day = nxt - timedelta(rng.choice((1, 1, 1, 2, 3, 0)))
    return day


def february(rng):
    """The last days of February and the days around 29 February."""
    year = rng.choice((2016, 2017, 2018, 2019, 2020, 2021, 2023, 2024, 2025, 2027, 2028))
    return date(year, 2, rng.choice((27, 28, 28, 29))) if year % 4 == 0 else date(year, 2, rng.choice((27, 28, 28)))


def daycount_cases():
    rng = Random(3101)
    while True:
        d1, d2 = pick_date(rng), pick_date(rng)
        if rng.random() < 0.25:
            d1, d2 = sorted((february(rng), february(rng)) if rng.random() < 0.5 else (february(rng), pick_date(rng)))
        if rng.random() < 0.08:
            d1 = february(rng)
        if rng.random() < 0.85 and d1 > d2:
            d1, d2 = d2, d1
        if rng.random() < 0.04:
            d2 = d1
        if rng.random() < 0.12:  # whole years apart, and the leap day as the start
            years = rng.randint(1, 4)
            if rng.random() < 0.5:
                d1 = date(rng.choice((2016, 2020, 2024, 2028)), 2, 29)
            d2 = date(d1.year + years, d1.month, d1.day) if (d1.month, d1.day) != (2, 29) or (d1.year + years) % 4 == 0 else d1 + timedelta(rng.randint(1, 800))
            if rng.random() < 0.4:
                d2 += timedelta(rng.choice((-1, 1)))
        if rng.random() < 0.3:
            d2 = d1 + timedelta(rng.randint(0, 800))
        yield {"unit": "daycount", "counter": rng.choice(COUNTERS), "from": d1.isoformat(), "to": d2.isoformat(),
               "termination": rng.choice((d2, d2, pick_date(rng))).isoformat()}


def plan(rng):
    effective = pick_date(rng, date(2019, 1, 1), 1800)
    months = rng.choice(TENORS)
    length = rng.randint(1, 60) * max(months, 1) + rng.choice((0, 0, 0, 1, 3, -2, 15))
    termination = effective + timedelta(rng.randint(max(length, 1) * 28 - 5, max(length, 1) * 31 + 5))
    if rng.random() < 0.4:  # the termination on a month end or on the day of the effective date
        termination = (date(termination.year + (termination.month == 12), termination.month % 12 + 1, 1) - timedelta(1)
                       if rng.random() < 0.6 else
                       date(effective.year + length // 12, effective.month, min(effective.day, 28)))
    if months and rng.random() < 0.3:  # an exact multiple of the tenor, or a few days off it
        total = effective.month - 1 + months * rng.randint(1, 20)
        year, month = effective.year + total // 12, total % 12 + 1
        last = (date(year + (month == 12), month % 12 + 1, 1) - timedelta(1)).day
        termination = date(year, month, min(effective.day, last)) + timedelta(rng.choice((0, 0, 0, -2, -1, 1, 2, 3)))
    if rng.random() < 0.02:
        termination = effective - timedelta(rng.randint(0, 5))
    tight = rng.random() < 0.15  # dates that sit next to each other, and a month end seed with an effective date just before the month end
    kind = rng.randint(0, 2)
    if tight and kind == 0:
        termination = effective + timedelta(rng.choice((0, 0, 1, 2, 3)))
    if tight and kind == 2 and months:
        end = date(termination.year + (termination.month == 12), termination.month % 12 + 1, 1) - timedelta(1)
        total = end.year * 12 + end.month - 1 - months * rng.randint(1, 8)
        low = date(total // 12, total % 12 + 1, 1)
        effective = date(low.year + (low.month == 12), low.month % 12 + 1, 1) - timedelta(rng.randint(1, 4))
        termination = end
    holidays = sorted({(effective + timedelta(rng.randint(0, max((termination - effective).days, 1)))).isoformat()
                       for _ in range(rng.choice((0, 0, 3, 8, 20)))})

    def inside(low, high):
        span = (high - low).days
        return (low + timedelta(rng.randint(0, span))).isoformat() if span >= 0 else None

    first = nxt = None
    if rng.random() < 0.3:
        first = inside(effective - timedelta(3), termination + timedelta(3))
    if rng.random() < 0.3:
        nxt = inside(effective - timedelta(3), termination + timedelta(3))
    weekend_start = tight and kind == 1 and months and termination > effective + timedelta(10)
    if weekend_start:
        effective += timedelta((5 - effective.weekday()) % 7)
        first = (effective + timedelta(rng.randint(1, 3))).isoformat()
    if rng.random() < 0.08:
        first = effective.isoformat()
    if rng.random() < 0.08:
        nxt = termination.isoformat()
    elif rng.random() < 0.06:
        nxt = effective.isoformat()
    return {"calendar": "weekends" if weekend_start else rng.choice(("weekends", "weekends", "null")), "holidays": holidays, "effective": effective.isoformat(),
            "termination": termination.isoformat(), "months": months, "convention": rng.choice(CONVENTIONS),
            "terminationConvention": rng.choice(CONVENTIONS), "rule": rng.choice(RULES) if rng.random() < 0.9 else "BACKWARD",
            "endOfMonth": rng.random() < 0.35, "first": first, "nextToLast": nxt}


def schedule_cases():
    rng = Random(3102)
    while True:
        yield {"unit": "schedule", **plan(rng)}


def bond_cases():
    rng = Random(3103)
    while True:
        case = plan(rng)
        if case["months"] == 0:
            case["months"] = rng.choice((6, 12))
        effective = date.fromisoformat(case["effective"])
        termination = date.fromisoformat(case["termination"])
        settlement = effective + timedelta(rng.randint(-20, max((termination - effective).days + 20, 1)))
        if rng.random() < 0.4:  # settlement right around a period end, where the payment date has not come yet
            total = effective.month - 1 + case["months"] * rng.randint(1, 8)
            year, month = effective.year + total // 12, total % 12 + 1
            last = (date(year + (month == 12), month % 12 + 1, 1) - timedelta(1)).day
            settlement = date(year, month, min(effective.day, last)) + timedelta(rng.randint(-1, 4))
        if rng.random() < 0.2:  # unadjusted period ends on a weekend, paid on the next business day: settlement between the two
            case.update(convention="UNADJUSTED", terminationConvention="UNADJUSTED", paymentConvention="FOLLOWING", calendar="weekends", rule="FORWARD",
                        first=None, nextToLast=None, endOfMonth=False)
            for k in range(1, 9):
                total = effective.month - 1 + case["months"] * k
                year, month = effective.year + total // 12, total % 12 + 1
                last = (date(year + (month == 12), month % 12 + 1, 1) - timedelta(1)).day
                end = date(year, month, min(effective.day, last))
                if end.weekday() == 5 and end < termination:
                    settlement = end + timedelta(1)
                    break
        yield {"unit": "bond", **case, "counter": rng.choice(COUNTERS), "rate": rng.choice((0.0125, 0.03, 0.0475, 0.05, 0.0625, 0.1, 0.00875)),
               "paymentConvention": rng.choice(CONVENTIONS), "settlement": settlement.isoformat()}


def cases(unit, count=COUNT):
    stream = {"daycount": daycount_cases, "schedule": schedule_cases, "bond": bond_cases}[unit]()
    return [next(stream) for _ in range(count)]
