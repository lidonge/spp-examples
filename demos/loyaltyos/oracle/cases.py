#!/usr/bin/env python3
import argparse
from datetime import date, timedelta
import json
import random

UNITS = ("earn", "redeem", "expire", "reverse")
MODES = ("NONE", "PER_LOT", "INACTIVITY")
TODAYS = tuple(map(date.fromisoformat, ("2024-02-29", "2025-02-28", "2025-04-30", "2025-01-31", "2025-07-15")))


def day(today, offset):
    return (today + timedelta(days=offset)).isoformat()


def make_case(unit, i, rng):
    today = TODAYS[i % len(TODAYS)]
    lots = []
    for j in range(5):
        opened = day(today, (-95, -95, -110, -40, -62)[j])
        if unit == "expire":
            deadline = (day(today, -5), day(today, 0), day(today, 1), day(today, 31), None)[j]
        else:
            deadline = (day(today, 2), day(today, 2), day(today, 2), None, day(today, -1))[j]
        lots.append(dict(bucketCode=j + 10, pointsBefore=rng.choice((0, 2, 7, 11, 29)),
                         opened=opened, expiresOn=deadline, sourceOriginal=j == 3))
    rng.shuffle(lots)

    debt = (i % 5) * 7 if i % 4 == 3 else 0
    if debt:
        for lot in lots:
            lot["pointsBefore"] = 0
    balance = sum(lot["pointsBefore"] for lot in lots) - debt
    data = dict(today=today.isoformat(), expiryMode=MODES[i % 3], months=1 + i % 3,
                changeDay=day(today, -76), lastActivity=day(today, (-110, -20, -91)[i % 3]),
                holdDays=0, requested=0, balanceBefore=balance, debtBefore=debt,
                earned=75 + rng.randrange(1000), redeemed=rng.randrange(50), pendingBefore=rng.randrange(50),
                lots=lots, rules=[], replaying=False, replayAmount=3 + i % 17,
                replayBalance=-20 + i % 60, originalKind="MISSING", originalAmount=0,
                originalPending=False, originalClaimed=False)
    if unit == "earn":
        data.update(requested=(1, 3, 29, 100, 203)[i % 5], holdDays=(0, 0, 3, 14)[(i // 3) % 4],
                    tier=("GOLD", "SILVER", None)[(i // 3) % 3], channel=("WEB", "STORE", None)[i % 3],
                    hasSpend=i % 11 != 9, spend=(0, 24, 25, 49, 50, 70, 100, 101)[i % 8],
                    replaying=i % 13 == 12)
        data["rules"] = [
            dict(active=True, purchase=True, multiplier=0.5 if i % 10 == 0 else 1.25),
            dict(active=True, purchase=True, multiplier=1.5, channel="WEB",
                 startsOn=day(today, 0 if i % 2 else -3), endsOn=day(today, 0 if i % 4 else -1)),
            dict(active=True, purchase=True, multiplier=2, tier="GOLD",
                 hasMin=True, minSpend=25, hasMax=True, maxSpend=100),
            dict(active=True, purchase=True, multiplier=0.75, hasEqual=True, equalSpend=50),
            dict(active=True, purchase=True, multiplier=2.5, startsOn=day(today, 1)),
            dict(active=False, purchase=True, multiplier=2),
            dict(active=True, purchase=False, multiplier=2),
        ]
    elif unit == "redeem":
        data.update(requested=(1, 5, max(1, balance), max(1, balance + 1), 21, 35)[i % 6],
                    replaying=i % 15 == 14)
    elif unit == "expire":
        # Use distinct due dates so the upstream order-by deadline fixes every intermediate balance.
        data.update(expiryMode=("PER_LOT", "PER_LOT", "NONE", "INACTIVITY", "INACTIVITY")[i % 5],
                    months=1 if i % 2 else 2, lastActivity=(None, day(today, -12), day(today, -31))[i % 3])
        if i % 2:
            data["changeDay"] = day(today, -41)
        if i % 7 == 0:
            data["changeDay"] = day(today, -8)
    else:
        variant = i % 12
        original_kind = ("EARN", "EARN", "REDEEM", "EARN", "REDEEM", "MISSING",
                         "FOREIGN", "REVERSE", "EARN", "REDEEM", "EARN", "EARN")[variant]
        amount = (3, 20, 17, 95, 5, 10, 4, 6, 8, 25, 0, 71)[variant]
        data.update(originalKind=original_kind, originalAmount=amount, originalPending=variant == 1,
                    originalClaimed=variant in (8, 9), replaying=variant == 9)
        if data["originalPending"]:
            data["pendingBefore"] += amount
    return {"id": f"{unit}-{i:04}", "unit": unit, "data": data}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("unit", choices=(*UNITS, "all"), default="all", nargs="?")
    parser.add_argument("--count", type=int, default=1200)
    args = parser.parse_args()
    for unit in UNITS if args.unit == "all" else (args.unit,):
        rng = random.Random(20261212 + UNITS.index(unit))
        for i in range(args.count):
            print(json.dumps(make_case(unit, i, rng), separators=(",", ":")))


if __name__ == "__main__":
    main()
