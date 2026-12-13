"""Deterministic grid of hospital bed plans."""
from datetime import date, timedelta
from random import Random

COUNT = 1280
EQUIPMENT = ("oxygen", "monitor", "isolation", "dialysis", "tv")
SPECIALTIES = ("cardio", "neuro", "ortho", "onco")
LIMITS = ("ANY_GENDER", "MALE_ONLY", "FEMALE_ONLY", "SAME_GENDER", "SAME_GENDER", "ANY_GENDER")


def subset(rng, items, most):
    return rng.sample(items, rng.randint(0, most))


def plan(rng):
    departments = []
    for d in range(rng.randint(1, 3)):
        departments.append({"id": f"D{d}", "minimumAge": rng.choice((None, None, 0, 12, 18, 40)),
                            "maximumAge": rng.choice((None, None, 17, 65, 90)),
                            "specialties": {s: rng.randint(1, 3) for s in subset(rng, SPECIALTIES, 3)}})
    rooms, beds = [], []
    for r in range(rng.randint(1, 5)):
        rooms.append({"id": f"R{r}", "department": rng.choice(departments)["id"], "capacity": rng.randint(1, 4),
                      "limitation": rng.choice(LIMITS), "equipments": subset(rng, EQUIPMENT, 3)})
        beds.extend({"id": f"B{r}.{b}", "room": f"R{r}"} for b in range(rng.randint(1, 3)))
    base = date(2026, 3, 1)
    stays = []
    for s in range(rng.randint(2, 14)):
        arrival = base + timedelta(rng.randint(0, 10))
        required = subset(rng, EQUIPMENT, 3)
        if required and rng.random() < 0.1:
            required = required + required[:1]
        stays.append({"id": f"S{s:02d}", "gender": rng.choice(("MALE", "FEMALE")), "age": rng.choice((rng.randint(0, 95), 12, 17, 18, 40, 65, 90)),
                      "preferredCapacity": rng.choice((None, None, 1, 2, 3)), "required": required,
                      "preferred": subset(rng, EQUIPMENT, 3), "arrival": arrival.isoformat(),
                      "departure": (arrival + timedelta(rng.choice((0, 0, 1, 2, 3, 6)))).isoformat(),
                      "specialty": rng.choice(SPECIALTIES + ("none",)),
                      "bed": None if rng.random() < 0.15 else rng.choice(beds)["id"]})
    return {"departments": departments, "rooms": rooms, "beds": beds, "stays": stays}


def cases(count=COUNT):
    rng = Random(4101)
    return [plan(rng) for _ in range(count)]
