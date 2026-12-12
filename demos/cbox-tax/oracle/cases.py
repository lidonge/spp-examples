"""Deterministic coverage grids for the three VAT scenarios."""
from base64 import b64encode
from itertools import islice, product
import json
from pathlib import Path
from random import Random

RATES = json.loads(Path(__file__).with_name("rates.json").read_text())
COUNTRIES = ("DE", "DK", "FR", "NL")
CATEGORIES = ("GENERAL_GOODS", "BOOK", "DIGITAL_SERVICE", "PROFESSIONAL_SERVICE", "MEDICAL_CARE")
PRICING = ("EXCLUSIVE", "INCLUSIVE")
OSS = ("UNSTATED", "BELOW", "OPTED_IN", "ABOVE")
COUNT = 1280


def split_cases():
    for rate, cents, mode, partial in product(
            (0, 1, 550, 700, 1900, 2000, 2100, 2500, 10000),
            (0, 1, -1, 2, -2, 3, -3, 27, -27, 100_000_000, -100_000_000),
            PRICING, (False, True)):
        yield {"priceCents": cents, "taxableCents": cents // 2 if partial else cents,
               "rateBps": rate, "pricing": mode}
    rng = Random(701)
    while True:
        cents = rng.randint(-100_000_000, 100_000_000)
        base = rng.randint(min(0, cents), max(0, cents))
        yield {"priceCents": cents, "taxableCents": base, "rateBps": rng.randrange(10001),
               "pricing": rng.choice(PRICING)}


def supply_cases():
    rng = Random(702)
    coverage = list(product(COUNTRIES, COUNTRIES, CATEGORIES, (False, True), (False, True), OSS))
    rng.shuffle(coverage)
    for index, (seller, buyer, category, business, validated, oss) in enumerate(coverage):
        date = "2026-09-22"
        certificate_country = (buyer, seller, rng.choice(COUNTRIES))[index % 3]
        certificates = [
            None,
            {"country": certificate_country, "starts": date, "ends": date},
            {"country": certificate_country, "starts": None, "ends": "2026-09-21"},
            {"country": certificate_country, "starts": "2026-09-23", "ends": None},
            {"country": certificate_country, "starts": None, "ends": None},
            {"country": certificate_country, "starts": "2026-09-01", "ends": "2026-09-30"},
        ]
        cents = rng.choice([0, 2, -3, 33, -490, rng.randint(-100_000_000, 100_000_000)])
        rates = [row for row in RATES if row["country"] != buyer] if index % 31 == 0 else RATES
        yield ({"seller": seller, "buyer": buyer, "businessBuyer": business, "validated": validated,
                "oss": oss, "suppliedOn": date, "certificate": certificates[index % len(certificates)],
                "line": {"category": category, "pricing": rng.choice(PRICING), "priceCents": cents}},
               rates)


def invoice_case(country, rounding, items, keys):
    lines = []
    order = sorted(keys, key=lambda key: b64encode(key.encode()) + b":0")
    for (cents, category, pricing), key in zip(items, keys, strict=True):
        lines.append({"key": key, "tieRank": order.index(key), "priceCents": cents,
                      "category": category, "pricing": pricing})
    return {"country": country, "invoiceRounding": rounding, "lines": lines}


def invoice_cases():
    rng = Random(703)
    for country, mode, rounding, cents in product(
            COUNTRIES, PRICING, (False, True),
            ((33, 33, 33), (-33, -33, -33), (4900, -490, -4410), (3,), (-3,),
             (34, 33, 33), (0, 0), (100_000_000, -100_000_000, 2))):
        items = [(amount, "GENERAL_GOODS", mode) for amount in cents]
        yield invoice_case(country, rounding, items, ("z", "a", "!")[:len(cents)])
    while True:
        size = rng.randint(1, 8)
        mode = rng.choice(PRICING)
        category = rng.choice(CATEGORIES)
        items = [(rng.choice((0, 1, 2, 3, -2, -3, 33, -33, rng.randint(-100_000_000, 100_000_000))),
                  rng.choice((category, category, rng.choice(CATEGORIES))),
                  rng.choice((mode, mode, rng.choice(PRICING)))) for _ in range(size)]
        keys = rng.sample(("z", "a", "!", "Z", "AA", "é", "22", "~"), size)
        yield invoice_case(rng.choice(COUNTRIES), rng.choice((False, True)), items, keys)


def cases(unit, count=COUNT):
    generated = {"split": split_cases, "supply": supply_cases, "invoice": invoice_cases}
    for item in islice(generated[unit](), count):
        if unit == "supply":
            request, rates = item
        else:
            request, rates = item, RATES if unit == "invoice" else []
        yield {"unit": unit, "input": request, "rates": rates}
