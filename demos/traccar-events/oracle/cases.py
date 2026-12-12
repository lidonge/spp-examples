"""Deterministic coverage grids for the overspeed and motion processors."""
from itertools import islice
from random import Random

COUNT = 1280
GAPS = (0, 500, 1000, 5000, 30000, 60000, 300000, 600000, 900000, 4000000)


def readings(rng, size):
    time = rng.randint(1, 1_000_000)
    ident = rng.randint(1, 5000)
    for _ in range(size):
        time += rng.choice(GAPS)
        ident += rng.randint(1, 3)
        yield {"id": ident, "fixTime": time, "deviceTime": time + rng.choice((0, 0, 123, -50))}


def overspeed_cases():
    rng = Random(901)
    while True:
        limit = rng.choice((0, 50, 60, 90.5, 120, 30.5))
        steps = []
        for step in readings(rng, rng.randint(1, 14)):
            step["speed"] = max(0, round(limit * rng.choice((0.5, 0.9, 1.0, 1.01, 1.2, 1.5, 2.0, 2.5)) * 2) / 2
                                + rng.choice((0, 0, 0.5, -0.5)))
            steps.append(step)
        yield {"unit": "overspeed", "limit": limit, "multiplier": rng.choice((1.0, 1.0, 1.25, 1.5, 2.0)),
               "minimalDuration": rng.choice((0, 1000, 5000, 30000, 300000)),
               "geofenceId": rng.choice((0, 3, 9)), "steps": steps}


def motion_cases():
    rng = Random(902)
    while True:
        steps = []
        moving = rng.random() < 0.5
        total = float(rng.randint(0, 1000))
        for step in readings(rng, rng.randint(1, 16)):
            if rng.random() < 0.35:
                moving = not moving
            total += rng.choice((0, 0, 10, 50, 100.5, 300, 1000))
            step["motion"] = moving
            step["distance"] = total
            step["ignition"] = rng.choice((None, None, True, False))
            steps.append(step)
        yield {"unit": "motion", "tripDistance": rng.choice((0, 100, 500.5, 1000)),
               "tripDuration": rng.choice((0, 60000, 300000)),
               "parkingDuration": rng.choice((0, 300000, 600000)),
               "noDataDuration": rng.choice((0, 600000, 3600000, 1_000_000_000)),
               "useIgnition": rng.random() < 0.5, "steps": steps}


def cases(unit, count=COUNT):
    return islice({"overspeed": overspeed_cases, "motion": motion_cases}[unit](), count)
