#!/usr/bin/env python3
"""Score timetables with the unmodified upstream constraint provider (Timefold) and with the generated S++, and compare."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "oracle"))
from cases import COUNT, cases

#   constraint -> (name in the S++ result, level of the score: 0 hard, 1 soft, sign: -1 penalty, +1 reward)
CONSTRAINTS = {"roomConflict": (0, -1), "teacherConflict": (0, -1), "studentGroupConflict": (0, -1),
               "teacherRoomStability": (1, -1), "teacherTimeEfficiency": (1, 1), "studentGroupSubjectVariety": (1, -1)}


def run(command, rows, prefix=""):
    payload = "".join(json.dumps(row) + "\n" for row in rows)
    process = subprocess.run(command, cwd=ROOT, input=payload, capture_output=True, text=True, timeout=900)
    if process.returncode:
        raise RuntimeError(f"{command[0]} failed ({process.returncode})\n{process.stderr[-6000:]}")
    records = [json.loads(line[len(prefix):]) for line in process.stdout.splitlines() if line.startswith(prefix)]
    if len(records) != len(rows):
        raise RuntimeError(f"{command[0]} returned {len(records)} records for {len(rows)} inputs")
    return records


def minutes(text):
    return int(text[:2]) * 60 + int(text[3:])


def request(case):
    """The adapter: a lesson row carries the columns of its timeslot, times of day become minutes since midnight."""
    slots = {t["id"]: t for t in case["timeslots"]}
    return {"plan": {"lessons": [
        {"code": l["id"], "subject": l["subject"], "teacher": l["teacher"], "group": l["group"], "slot": l["timeslot"],
         "day": slots[l["timeslot"]]["day"], "start": minutes(slots[l["timeslot"]]["start"]), "end": minutes(slots[l["timeslot"]]["end"]),
         "room": l["room"]} for l in case["lessons"]]}}


def difftest(build, count):
    grid = cases(count)
    original = run(["java", "-cp", (ROOT / ".scratch/oracle/classpath").read_text().strip(), "Driver"], grid)
    generated = run(["java", "-cp", (build / "classpath").read_text().strip(), "SppRunner"],
                    [{"scenario": "scoreTimetable", "request": request(case)} for case in grid], "@RESULT ")
    fields = differences = 0
    for index, (wanted, raw) in enumerate(zip(original, generated, strict=True)):
        plan = raw["plan"]
        got = {name: [0, 0] for name in CONSTRAINTS}
        for name, (level, sign) in CONSTRAINTS.items():
            got[name][level] = sign * (plan[name] or 0)
        got["total"] = [-(plan["hard"] or 0), plan["soft"] or 0]
        for name, score in wanted.items():
            fields += 1
            if [int(p) for p in score.split("/")] != got[name]:
                if differences < 6:
                    print(f"case {index} {name}: original={score}, S++={got[name]}")
                differences += 1
    lessons = sum(len(c["lessons"]) for c in grid)
    print(f"timetable: {len(grid)} timetables ({lessons} lessons), {fields} compared scores, {differences} differences")
    return differences == 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, default=ROOT / ".scratch/spp")
    parser.add_argument("--count", type=int, default=COUNT)
    args = parser.parse_args()
    try:
        return 0 if difftest(args.build, args.count) else 1
    except subprocess.TimeoutExpired:
        print("timetable: did not terminate within 900 s")
        return 2
    except RuntimeError as error:
        if "SppRunner failed" not in str(error) and "java failed" not in str(error):
            raise
        print(f"timetable: S++ crashed: {str(error).splitlines()[-1][:120]}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
