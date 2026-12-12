"""Deterministic Tania crop-batch cases: creation checks and operation sequences."""
import random

COUNT = 1000
UNITS = ("sow", "move", "harvest", "dump", "lifecycle")
AREAS = {"A": "SEEDING", "B": "SEEDING", "C": "GROWING", "D": "GROWING", "E": "STORAGE"}
NAMES = list(AREAS) + ["X"]          # X is not known to the area service
HARVEST_TYPES = ["ALL", "ALL", "PARTIAL", "PARTIAL", "BULK"]
UNITS_OF_WEIGHT = ["Kg", "Gr", "Lb"]


def sow_case(rng):
    return {
        "areas": AREAS,
        "create": {
            "area": rng.choice(NAMES),
            "type": rng.choice(["SEEDING", "GROWING", "SEEDING", "GROWING", "FLOWER"]),
            "qty": rng.choice([-3, 0, 1, 5, 100, 100, 640]),
            "container": rng.choice(["TRAY", "TRAY", "POT", "BAG"]),
            "cell": rng.choice([-1, 0, 1, 24, 24]),
        },
        "ops": [],
    }


def quantity(rng, held):
    """Mostly sizes that fit what the generator believes the area holds, including all of it and one too many."""
    return rng.choice([-1, 0, 1, held, held, held + 1, rng.randint(1, max(held, 1)), rng.randint(1, max(held, 1))])


def allowed(src, dst):
    kinds = AREAS
    return dst in kinds and (kinds[dst] in ("SEEDING", "GROWING") if kinds.get(src) == "SEEDING"
                             else kinds.get(src) == "GROWING" and kinds[dst] == "GROWING")


def operation(rng, kinds, plants):
    kind = rng.choice(kinds)
    area = rng.choice(NAMES if rng.random() < 0.15 else list(plants))
    if kind == "move":
        step = {"op": "move", "from": area, "to": rng.choice(NAMES), "qty": quantity(rng, plants.get(area, 0))}
        if allowed(step["from"], step["to"]) and step["from"] != step["to"] and 0 < step["qty"] <= plants.get(area, 0):
            plants[step["from"]] -= step["qty"]
            plants[step["to"]] = plants.get(step["to"], 0) + step["qty"]
        return step
    if kind == "harvest":
        step = {"op": "harvest", "area": area, "type": rng.choice(HARVEST_TYPES),
                "produced": rng.randrange(0, 160) / 4, "unit": rng.choice(UNITS_OF_WEIGHT)}
        if step["type"] == "ALL" and AREAS.get(area) == "GROWING":
            plants[area] = 0
        return step
    step = {"op": "dump", "area": area, "qty": quantity(rng, plants.get(area, 0))}
    if 0 < step["qty"] <= plants.get(area, 0):
        plants[area] -= step["qty"]
    return step


def sequence_case(rng, kinds, steps):
    qty = rng.choice([1, 3, 10, 24, 100])
    case = {"areas": AREAS,
            "create": {"area": rng.choice("ABCD"), "type": "SEEDING", "qty": qty, "container": "TRAY", "cell": 24},
            "ops": []}
    plants = {case["create"]["area"]: qty}
    for _ in range(steps):
        case["ops"].append(operation(rng, kinds, plants))
    return case


def cases(unit, count=COUNT):
    rng = random.Random(f"tania-{unit}")
    kinds = {"move": ["move"], "harvest": ["move", "harvest"], "dump": ["move", "dump"],
             "lifecycle": ["move", "harvest", "dump"]}
    for _ in range(count):
        yield sow_case(rng) if unit == "sow" else sequence_case(rng, kinds[unit], rng.randint(2, 9))
