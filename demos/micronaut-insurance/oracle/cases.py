"""Deterministic cases for the ASC Lab insurance slice: pricing, termination, policy account, offer expiry."""
from datetime import date, timedelta
import random

COUNT = 1500
UNITS = ("price", "terminate", "balance", "expired")
COVER_CODES = ["C1", "C2", "C3", "C4", "C5"]


def price_case(rng):
    product = rng.choice(["TRI", "TRI", "HSI", "HSI", "HSI", "FAI", "CAR"])
    answers = {}
    if product == "TRI":
        answers = {"NUM_OF_ADULTS": rng.randint(0, 6), "NUM_OF_CHILDREN": rng.randint(0, 5),
                   "DESTINATION": rng.choice(["EUR", "WORLD", "ASIA"])}
    elif product == "HSI":
        answers = {"AREA": rng.choice([0, 1, 25, 95.5, 120.25, 300, 87.35]), "NUM_OF_CLAIM": rng.randint(0, 4),
                   "FLOOD": rng.choice(["YES", "NO"]), "TYP": rng.choice(["APT", "HOUSE"] * 4 + ["CASTLE"])}
    elif product == "FAI":
        answers = {"NUM_OF_CLAIM": rng.randint(0, 5), "FLOOD": rng.choice(["YES", "NO"])}
    else:
        answers = {"NUM_OF_CLAIM": rng.randint(0, 5)}
    pool = COVER_CODES if rng.random() < 0.12 else COVER_CODES[:{"TRI": 3, "CAR": 1}.get(product, 4)]
    covers = sorted(rng.sample(pool, rng.randint(1, len(pool))))
    return {"unit": "price", "product": product, "from": "2018-01-01", "to": "2018-12-31", "covers": covers,
            "answers": answers}


def money(rng, high=999):
    return f"{rng.randint(0, high)}.{rng.randint(0, 99):02d}"


def terminate_case(rng):
    start = date(2018, 1, 1) + timedelta(days=rng.randint(0, 1100))
    end = start + timedelta(days=rng.choice([27, 89, 180, 364, 365, 400]))
    covers = {code: money(rng) for code in rng.sample(COVER_CODES, rng.randint(1, 4))}
    dates, low, high = [], start - timedelta(days=12), end + timedelta(days=12)
    for _ in range(rng.randint(1, 4)):
        at = low + timedelta(days=rng.randint(0, (high - low).days))
        dates.append(at.isoformat())
        if start <= at <= end:
            high = min(high, at + timedelta(days=12))
    return {"unit": "terminate", "from": start.isoformat(), "to": end.isoformat(), "covers": covers,
            "terminations": dates}


def balance_case(rng):
    base = date(2018, 1, 1)
    entries = [{"kind": rng.choice(["expected", "in", "out"]), "amount": money(rng, 400),
                "date": (base + timedelta(days=rng.randint(0, 120))).isoformat()} for _ in range(rng.randint(0, 8))]
    at = [(base + timedelta(days=rng.randint(-5, 130))).isoformat() for _ in range(rng.randint(1, 4))]
    return {"unit": "balance", "entries": entries, "at": at}


def expired_case(rng):
    created = date(2018, 1, 1) + timedelta(days=rng.randint(0, 900))
    return {"unit": "expired", "created": created.isoformat(),
            "at": (created + timedelta(days=rng.randint(-3, 70))).isoformat()}


def cases(unit, count=COUNT):
    rng = random.Random(f"insurance-{unit}")
    make = {"price": price_case, "terminate": terminate_case, "balance": balance_case, "expired": expired_case}[unit]
    for _ in range(count):
        yield make(rng)
