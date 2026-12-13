"""Deterministic grid of flight crew rosters (flights, crew members with skills and days off, and one crew member per seat)."""
from datetime import datetime, timedelta, timezone
from random import Random

COUNT = 1280
AIRPORTS = ("AMS", "BRU", "CDG", "FRA", "LHR")
SKILLS = ("captain", "first-officer", "purser", "attendant")
BASE = datetime(2026, 3, 1, tzinfo=timezone.utc)


def stamp(minutes):
    return (BASE + timedelta(minutes=minutes)).strftime("%Y-%m-%dT%H:%M:%SZ")


def roster(rng):
    airports = list(AIRPORTS[:rng.randint(2, 5)])
    employees = []
    for e in range(rng.randint(1, 6)):
        employees.append({"id": f"E{e}", "home": rng.choice(airports),
                          "skills": rng.sample(SKILLS, rng.randint(0, 3)),
                          "off": sorted({(BASE + timedelta(days=rng.randint(0, 4))).date().isoformat() for _ in range(rng.randint(0, 3))})})
    flights = []
    for f in range(rng.randint(1, 8)):
        departure = rng.randint(0, 4 * 1440)
        if flights and rng.random() < 0.3:
            # leave exactly when or shortly after another flight lands, or at the same time as one departs
            other = rng.choice(flights)
            departure = other["_arr"] + rng.choice((-30, 0, 0, 5, 60)) if rng.random() < 0.6 else other["_dep"]
        duration = rng.choice((30, 60, 120, 180, 360, 600, 900))
        flights.append({"id": f"F{f:02d}", "from": rng.choice(airports), "to": rng.choice(airports),
                        "dep": stamp(departure), "arr": stamp(departure + duration), "_dep": departure, "_arr": departure + duration})
    assignments = []
    for f in flights:
        for index in range(rng.randint(1, 3)):
            employee = rng.choice(employees)["id"]
            assignments.append({"id": f"{f['id']}-{index}", "flight": f["id"], "index": index, "skill": rng.choice(SKILLS),
                                "employee": employee})
    for f in flights:
        del f["_dep"], f["_arr"]
    return {"airports": airports, "employees": employees, "flights": flights, "assignments": assignments}


def cases(count=COUNT):
    rng = Random(4301)
    return [roster(rng) for _ in range(count)]
