"""Deterministic small, boundary-heavy cases shared by both implementations."""

from datetime import datetime, timedelta, timezone
import json
import random
import sys

POLICIES = {
    "DO_NOT_SUBTRACT_EXPIRED_STOCK": 0,
    "SUBTRACT_EXPIRED_STOCK": 0,
    "SUBTRACT_EXPIRING_WITHIN_MONTH": 30,
    "SUBTRACT_EXPIRING_WITHIN_QUARTER": 90,
    "SUBTRACT_EXPIRING_WITHIN_HALF_YEAR": 180,
    "SUBTRACT_EXPIRING_WITHIN_YEAR": 365,
}
UNITS = ("posting", "transfer", "adjustment", "availability")


def stock(unit, rng, i):
    primary = rng.choice([0, 1, 2, 9, 255, rng.randrange(1000)])
    other = rng.randrange(1000)
    case = dict(unit=unit, primary=primary, other=other, hasInventory=True, depot=True,
                otherHasInventory=True, sameDepot=False, samePosition=False, duplicateTime=False)
    if unit == "posting":
        receipt = i % 2 == 0
        case.update(operation="receipt" if receipt else "issue",
                    amount=rng.choice([-2, 0, 1, other + 1]) if receipt else rng.randint(1, max(1, primary)),
                    existingLot=i % 4 == 0, hasInventory=i % 11 != 0, depot=i % 13 != 0)
        if receipt:
            # The counterparty models upstream goods in transit.
            case["other"] = max(other, case["amount"])
        else:
            case["primary"] = max(primary, case["amount"])
    elif unit == "transfer":
        same_position = i % 11 == 0
        same_depot = same_position or i % 3 == 0
        transfer_out = i % 2 == 0
        amount = rng.choice([-1, 0, 1, primary, primary + 1, rng.randrange(100)])
        if not transfer_out and 0 < amount <= primary:
            # The original inbound validation checks the primary (receiving) bin.
            # Keep the actual sending bin solvent for comparable accepted cases.
            other = max(other, amount)
        case.update(amount=amount, sameDepot=same_depot, samePosition=same_position,
                    otherHasInventory=same_depot or i % 13 != 0, transferOut=transfer_out,
                    other=primary if same_position else other)
    else:
        case.update(amount=rng.choice([-1, 0, 1, primary, primary + 1, rng.randrange(1500)]),
                    duplicateTime=i % 7 == 0, other=2000)
    return case


def availability(rng, i, today):
    policy = tuple(POLICIES)[i % len(POLICIES)]
    horizon = POLICIES[policy]
    recorded = ["CREDIT", "DEBIT", "INVENTORY", "PRODUCT_INVENTORY"]
    recall = {lot: rng.randrange(7) == 0 for lot in range(1, 4)}
    hold = {bin_code: bin_code != 0 and rng.randrange(5) == 0 for bin_code in range(3)}
    expiries = {}
    for lot in recall:
        d = rng.choice([None, -1, 0, 1, horizon - 1, horizon, horizon + 1, 366])
        expiries[lot] = None if d is None else (today + timedelta(days=d)).isoformat()
    slots = [
        dict(lot=lot, bin=bin_code, expiration=expiries[lot], hold=hold[bin_code], recalled=recall[lot])
        for lot in recall for bin_code in hold
    ]
    rows = []
    for txn in range(1, rng.randint(4, 18)):
        kind = rng.choice(recorded if i % 4 else recorded[:2])
        for _ in range(rng.randint(1, 4)):
            rows.append(dict(product=rng.choice([1, 1, 2]), lot=rng.randint(1, 3), bin=rng.randrange(3),
                             transactionNumber=txn, kind=kind, quantity=rng.randrange(25)))
    # The upstream expiry aggregate is called for a nonempty product group.
    rows.append(dict(product=1, lot=1, bin=0, transactionNumber=50, kind="CREDIT", quantity=rng.randrange(20)))
    rng.shuffle(rows)
    picks = [dict(lot=rng.randint(1, 3), bin=rng.randrange(3), quantity=rng.randrange(14))
             for _ in range(rng.randrange(18))]
    return dict(unit="availability", product=1, rows=rows, slots=slots, picks=picks, policy=policy, asOf=today.isoformat())


def generate(unit, count, today=None):
    rng = random.Random(51863 + UNITS.index(unit))
    today = today or datetime.now(timezone.utc).date()
    for i in range(count):
        yield availability(rng, i, today) if unit == "availability" else stock(unit, rng, i)


if __name__ == "__main__":
    for case in generate(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1200):
        print(json.dumps(case, separators=(",", ":")))
