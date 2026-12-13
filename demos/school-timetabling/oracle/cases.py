"""Deterministic grid of school timetables (timeslots, rooms and lessons; every lesson has a timeslot and a room)."""
from random import Random

COUNT = 1280
DAYS = ("MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY")
SUBJECTS = ("Math", "Physics", "Chemistry", "History", "Art", "Music")


def clock(minutes):
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def timetable(rng):
    timeslots = []
    for t in range(rng.randint(2, 14)):
        start = rng.choice((480, 510, 540, 570, 600, 615, 630, 645, 660, 690, 720, 750, 780, 810, 840, 900))
        length = rng.choice((0, 30, 45, 60, 60, 60, 90))
        timeslots.append({"id": f"T{t:02d}", "day": rng.choice(DAYS[:3] + DAYS[:5] + DAYS[3:]), "start": clock(start), "end": clock(start + length)})
    if rng.random() < 0.4:
        # a slot that starts exactly when another one ends, and one that starts 30 and 31 minutes later: the break limit is inclusive
        first = rng.choice(timeslots)
        end = int(first["end"][:2]) * 60 + int(first["end"][3:])
        for gap in rng.sample((0, 29, 30, 31), 2):
            timeslots.append({"id": f"T{len(timeslots):02d}", "day": first["day"], "start": clock(end + gap), "end": clock(end + gap + 60)})
    rooms = [{"id": f"R{r}"} for r in range(rng.randint(1, 4))]
    teachers, groups, subjects = rng.randint(1, 4), rng.randint(1, 4), rng.randint(1, 4)
    lessons = []
    for n in range(rng.randint(2, 24)):
        lessons.append({"id": f"L{n:02d}", "subject": SUBJECTS[rng.randrange(subjects)], "teacher": f"Teacher{rng.randrange(teachers)}",
                        "group": f"Group{rng.randrange(groups)}", "timeslot": rng.choice(timeslots)["id"], "room": rng.choice(rooms)["id"]})
    return {"timeslots": timeslots, "rooms": rooms, "lessons": lessons}


def cases(count=COUNT):
    rng = Random(4201)
    return [timetable(rng) for _ in range(count)]
