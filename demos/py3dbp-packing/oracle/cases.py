"""Deterministic coverage grid for the packing unit."""
from random import Random

COUNT = 1280
SIZES = ("1", "2", "2.5", "3", "3.5", "1.5", "4", "5", "6", "7.25", "8", "10", "12.345", "0.5", "0.049", "1.0005", "2.45", "4.55")


def size(rng, top):
    value = rng.choice(SIZES) if rng.random() < 0.5 else str(rng.randint(1, top))
    return value


def packing_cases():
    rng = Random(913)
    index = 0
    while True:
        index += 1
        top = rng.choice((6, 10, 16))
        case = {"unit": "pack", "places": rng.choice((0, 0, 1, 1, 2, 3, 3)), "biggerFirst": rng.random() < 0.5,
                "distribute": rng.random() < 0.4, "bins": [], "items": []}
        for n in range(rng.randint(1, 3)):
            dims = [str(rng.randint(top // 2 + 2, top + 6)) if rng.random() > 0.3 else rng.choice(("6.5", "7.5", "8.25", "9.15", "10.5"))
                    for _ in range(3)]
            if case["bins"] and rng.random() < 0.25:
                dims = [case["bins"][-1][k] for k in ("width", "height", "depth")]
            case["bins"].append({"name": f"B{n}", "width": dims[0], "height": dims[1], "depth": dims[2],
                                 "maxWeight": rng.choice(("10", "20.5", "35", "50", "100", "7.125"))})
        if case["places"] == 1 and rng.random() < 0.3:  # 2031.25 is a tie when rounded to one place: half-even gives 2031.2
            pair = [("12.5", "12.5", "13"), ("2031.2", "1", "1")]
            rng.shuffle(pair)
            case["bins"][:2] = [{"name": f"B{n}", "width": w, "height": h, "depth": d, "maxWeight": "50"}
                                for n, (w, h, d) in enumerate(pair)]
        pool = [(size(rng, top // 2), size(rng, top // 2), size(rng, top // 2)) for _ in range(rng.randint(1, 3))]
        for n in range(rng.randint(1, 9)):
            w, h, d = rng.choice(pool) if rng.random() < 0.35 else (size(rng, top // 2 + 1), size(rng, top // 2 + 1), size(rng, top // 2 + 1))
            case["items"].append({"name": f"I{n}", "width": w, "height": h, "depth": d,
                                  "weight": rng.choice(("1", "2", "2.5", "3", "5", "0.25", "8.4999", "12", "0.0005", "1.5", "2.4996", "3.45"))})
        if rng.random() < 0.3:  # volumes that tie or split depending on how they are rounded
            for n, (w, h, d) in enumerate(rng.sample((("1.5", "1.5", "1.5"), ("1", "1", "3.4"), ("1", "1.7", "2"), ("3.4", "1", "1"), ("2", "2", "0.85")), 3)):
                case["items"].append({"name": f"T{n}", "width": w, "height": h, "depth": d, "weight": "1"})
        if rng.random() < 0.5:  # a weight limit that equals the weight of the first few items, give or take rounding
            from decimal import Decimal
            total = sum((Decimal(i["weight"]) for i in case["items"][:rng.randint(1, 4)]), Decimal(0))
            for b in case["bins"]:
                b["maxWeight"] = str(total + rng.choice((Decimal(0), Decimal("0.0004"), Decimal("-0.0004"), Decimal("0.0006"))))
        yield case


def cases(unit, count=COUNT):
    generator = packing_cases()
    return [next(generator) for _ in range(count)]
