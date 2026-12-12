"""Seeded case inputs shared by the original and generated S++ runners."""

import argparse
from datetime import date, timedelta
import json
import random

UNITS = ("inventory", "pricing", "cancellation", "folio")
LIVE = ("Confirmed", "Checked In", "Held", "Pending Payment")
STATUS = dict(zip((*LIVE, "Cancelled", "Checked Out", "No Show"),
                  ("CONFIRMED", "CHECKED_IN", "HELD", "PENDING_PAYMENT",
                   "CANCELLED", "CHECKED_OUT", "NO_SHOW")))
START = date(2027, 1, 13)


def day(offset):
    return str(START + timedelta(days=offset))


def money(cents):
    sign = "-" if cents < 0 else ""
    units, remainder = divmod(abs(cents), 100)
    return f"{sign}{units}.{remainder:02d}"


def inventory(rng, i):
    first = rng.randint(-20, 20)
    length = i % 7
    total = rng.randint(1, 12)
    physical = rng.randrange(total + 1)
    requested = 1 + i % 4
    nights = [
        dict(night=day(first + j), capacity=rng.randint(1, total), groupHeld=0)
        for j in range(max(length, 1))
    ]
    existing = []
    for _ in range(rng.randrange(total + 4)):
        arrive = first + rng.randint(-3, max(1, length) + 1)
        depart = arrive + rng.randint(0, 5)
        existing.append(dict(arrival=day(arrive), departure=day(depart),
                             status=rng.choice(tuple(STATUS.values()))))
    for night in nights:
        night["groupHeld"] = rng.randint(0, min(2, night["capacity"]))
    # Exact fit, failure on the last night, and adjacency with a same-day stay.
    if i % 12 < 3:
        physical = requested
        total = requested + 1
        existing = [
            dict(arrival=day(first - 1), departure=day(first), status="CONFIRMED"),
            dict(arrival=nights[-1]["night"], departure=nights[-1]["night"], status="HELD"),
            dict(arrival=day(first), departure=day(first + 8), status="CANCELLED"),
        ]
        for night in nights:
            night.update(capacity=total, groupHeld=0)
        if i % 12 == 1:
            nights[-1]["groupHeld"] = 1
        if i % 12 == 2:
            physical -= 1
    return dict(arrival=day(first), departure=day(first + length), roomCount=total,
                stay=dict(requested=requested, physicalFree=physical, existing=existing),
                roomNights=nights)


def modifier(kind, rng, *, plan=False):
    if kind == "PERCENT":
        return money(rng.randint(-9500, 8200))
    if kind == "AMOUNT":
        return money(rng.randint(-35000 if plan else -2200, 25000))
    return money(rng.randrange(50000))


def pricing(rng, i):
    kinds = ("NONE", "PERCENT", "AMOUNT", "ABSOLUTE")
    first = rng.randint(-38, 40)
    count = 1 + i % 9
    plan = kinds[i % len(kinds)]
    return dict(
        arrival=day(first),
        baseRate=money(rng.randrange(2500, 55000)) if i % 17 else "0.00",
        agreedRate=money(rng.randrange(2500, 55000)) if i % 5 == 1 else "0.00",
        plan=plan, planValue=modifier(plan, rng, plan=True),
        nights=[
            dict(season=(kind := rng.choice(kinds)), seasonValue=modifier(kind, rng))
            for _ in range(count)
        ],
    )


def cancellation(rng, i):
    first = rng.randint(-40, 40)
    days_before = rng.randint(-8, 30)
    free_days = rng.choice((0, 1, 3, 7, 14))
    if i % 5 < 2:
        days_before = free_days - i % 5
    thresholds = rng.sample(range(0, 16), rng.randint(1, 5)) if i % 4 else []
    if thresholds and i % 5 == 2:
        days_before = min(thresholds)
    if thresholds and i % 5 == 3:
        days_before = min(thresholds) - 1
    tiers = [dict(threshold=t, percent=rng.choice((0, 12, 20, 40, 60, 76, 100)))
             for t in thresholds]
    return dict(today=day(first - days_before), arrival=day(first), freeDays=free_days,
                basis=rng.choice(("NONE", "FIRST_NIGHT", "FULL_STAY")),
                nonRefundable=i % 7 == 0, firstNight=money(rng.randrange(40000)),
                subtotal=money(rng.randrange(350000)), tiers=tiers)


def folio(rng, i):
    charges = [
        dict(amount=money(rng.randint(-18000, 35000)),
             taxRate=rng.choice(("0.00", "5.00", "18.00", "7.25", "0.01", "12.50")))
        for _ in range(i % 9)
    ]
    payments = [dict(amount=money(rng.randint(-16000, 39000))) for _ in range(i % 6)]
    if i % 17 in (0, 1):
        # Double rounding crosses the half-cent, in either direction.
        charges = [dict(amount=money(1 if i % 17 == 0 else -1), taxRate="49.99")]
    return dict(closed=i % 5 == 0, roundTotal=i % 3 != 0,
                savedAdjustment=rng.choice(("0.00", "0.0051", "-0.0149")),
                charges=charges, payments=payments)


GENERATORS = {fn.__name__: fn for fn in (inventory, pricing, cancellation, folio)}


def generate(unit, count, seed):
    rng = random.Random(seed)
    for number in range(count):
        yield GENERATORS[unit](rng, number)
    if unit == "cancellation":
        # Exercise both sides of a binary midpoint and ties of both parities.
        pairs = [(cents, percent) for cents in (1, 3, 25, 75, 113, 115, 535, 19999)
                 for percent in (12.5, 25, 50, 62.5, 75)]
        # These fractions also distinguish (amount * pct) / 100 from amount * (pct / 100).
        pairs.extend([(45000, 33.33), (17500, 0.1), (500, 0.7), (125, 2.8), (6500, 1.1), (7000, 17.35)])
        for cents, percent in pairs:
            yield dict(today=day(0), arrival=day(3), freeDays=0, basis="NONE",
                       nonRefundable=False, firstNight="0.00", subtotal=money(cents),
                       tiers=[dict(threshold=0, percent=percent)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("unit", choices=UNITS)
    parser.add_argument("--count", type=int, default=1200, help="seeded cases per unit, plus fixed regressions")
    parser.add_argument("--seed", type=int, default=2809)
    args = parser.parse_args()
    for case in generate(args.unit, args.count, args.seed):
        print(json.dumps(case, separators=(",", ":")))
