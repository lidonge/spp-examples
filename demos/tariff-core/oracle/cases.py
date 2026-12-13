"""Deterministic coverage grids for the three tariff units."""
from datetime import date, timedelta
from decimal import Decimal
from random import Random

COUNT = 1280
PERIODS = ("day", "billing_period", "month", "quarter", "year")
REGISTERS = ("general", "controlled_load_1", "controlled_load_2")
DIRECTIONS = ("import", "export")


def money(rng, places):
    return str(Decimal(rng.randint(0, 99999)).scaleb(-places))


def blocks_cases():
    rng = Random(2101)
    while True:
        tiers = []
        count = rng.randint(1, 4)
        limit = Decimal(0)
        for n in range(count):
            last = n == count - 1
            limit += Decimal(rng.randint(1, 400)) / rng.choice((1, 2, 4, 10))
            tiers.append({"rate": money(rng, rng.choice((2, 4, 6))), "upTo": None if last and rng.random() < 0.85 else str(limit)})
        empty = rng.random() < 0.05
        if empty:
            tiers = []
        case = {"unit": "blocks", "period": rng.choice(PERIODS), "prorate": rng.random() < 0.6, "tiers": tiers,
                "quantity": "0" if empty and rng.random() < 0.5 else str(Decimal(rng.randint(0, 150000)).scaleb(-rng.choice((0, 2, 3)))) if rng.random() > 0.03 else "-1.5",
                "used": "-3" if rng.random() < 0.03 else str(rng.choice((0, 0, 0, 10, 25.5, 100, 250.25, 399, 12.125))),
                "periodDays": str(rng.choice((1, 7, 28, 29, 30, 31, 90, 91, 92, 365, 366, 73, 146)))}
        yield case


def key_cases():
    rng = Random(2102)
    while True:
        day = date(2020, 1, 1) + timedelta(rng.randint(0, 2600))
        yield {"unit": "key", "period": rng.choice(PERIODS), "day": day.isoformat(),
               "billingStart": (day - timedelta(rng.randint(0, 120))).isoformat()}


def window(rng):
    start = rng.choice(("00:00", "06:00", "07:00", "11:00", "16:00", "21:00", "22:30", "23:59"))
    end = rng.choice((start, start, "00:00", "07:00", "09:30", "16:00", "21:00", "23:30"))
    days = rng.sample(range(7), rng.randint(2, 7))
    return {"days": days, "start": start, "end": end}


def component(rng):
    kind = rng.choices(("usage", "fixed", "demand"), (12, 1, 1))[0]
    if kind != "usage":
        return {"kind": kind, "rate": "1.5", "register": rng.choices(REGISTERS, (12, 1, 1))[0]}
    spec = {"kind": "usage", "register": rng.choices(REGISTERS, (12, 1, 1))[0], "direction": rng.choices(DIRECTIONS, (9, 1))[0],
            "stack": rng.random() < 0.1, "season": rng.choice((None, None, None, None, "summer", "winter", "shoulder")),
            "windows": [window(rng) for _ in range(rng.randint(1, 3))] if rng.random() < 0.5 else None,
            "rate": money(rng, 4) if rng.random() < 0.8 else None, "blocks": money(rng, 4) if rng.random() < 0.12 else None,
            "source": None}
    if rng.random() < 0.2:
        spec["source"] = {"entity": rng.choice(("sensor.spot", "sensor.feed")), "multiplier": str(rng.choice((1, 1.5, 0.8))),
                          "adder": money(rng, 3), "unitScale": rng.choice(("1", "0.001", "0.01"))}
    return spec


def select_cases():
    rng = Random(2103)
    while True:
        names = rng.sample(("summer", "winter", "shoulder"), rng.randint(0, 3))
        seasons = []
        for name in names:
            seasons.append({"name": name, "from": f"{rng.randint(1, 12):02d}-{rng.choice((1, 1, 15, 28, 29)):02d}",
                            "to": f"{rng.randint(1, 12):02d}-{rng.choice((1, 1, 15, 28, 29)):02d}"})
        day = date(2024, 1, 1) + timedelta(rng.randint(0, 800))
        for season in seasons:  # boundaries on the day itself, and seasons that start and end on one day
            if rng.random() < 0.3:
                season["from"] = f"{day.month:02d}-{day.day:02d}"
            if rng.random() < 0.3:
                season["to"] = f"{day.month:02d}-{day.day:02d}"
            if rng.random() < 0.1:
                season["to"] = season["from"]
        holidays = [(day + timedelta(rng.randint(-1, 1))).isoformat() for _ in range(rng.randint(0, 2))]
        yield {"unit": "select", "seasons": seasons, "treatment": rng.choice(("none", "as_weekend", "as_weekend", "own_schedule")),
               "components": [component(rng) for _ in range(rng.randint(1, 6))], "day": day.isoformat(),
               "time": rng.choice(("00:00:00", "03:15:00", "06:59:00", "07:00:00", "09:29:00", "10:00:00", "16:00:00",
                                   "20:59:00", "21:00:00", "22:29:00", "23:30:00", "23:59:00", "12:00:00")),
               "register": rng.choices(REGISTERS, (12, 1, 1))[0], "direction": rng.choices(DIRECTIONS, (9, 1))[0],
               "holidays": holidays,
               "resolved": rng.choice((None, {"sensor.spot": "0.25"}, {"sensor.spot": "0.3", "sensor.feed": "0.0875"}, {}))}


def cases(unit, count=COUNT):
    generator = {"blocks": blocks_cases, "key": key_cases, "select": select_cases}[unit]()
    return [next(generator) for _ in range(count)]
