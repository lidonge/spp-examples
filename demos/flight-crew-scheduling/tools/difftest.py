#!/usr/bin/env python3
"""Score crew rosters with the unmodified upstream constraint provider (Timefold) and with the generated S++, and compare."""
import argparse
from datetime import datetime
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "oracle"))
from cases import COUNT, cases

#   constraint -> (level of the score: 0 hard, 1 soft, weight in the S++ result)
CONSTRAINTS = {"requiredSkill": (0, "missingSkill", 100), "flightConflict": (0, "overlap", 10),
               "transferBetweenTwoFlights": (0, "transfer", 1), "employeeUnavailability": (0, "unavailable", 10),
               "firstAssignmentNotDepartingFromHome": (1, "awayStart", 1000), "lastAssignmentNotArrivingAtHome": (1, "awayEnd", 1000)}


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
    return int(datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp() // 60)


def request(case):
    """The adapter: a leg row carries the columns of its flight; instants become minutes since the epoch (S++ has no instant type)
    and each end of a flight also gives its UTC date."""
    flights = {f["id"]: f for f in case["flights"]}
    return {"roster": {
        "staff": [{"code": e["id"], "home": e["home"], "skills": e["skills"]} for e in case["employees"]],
        "offs": [{"staff": e["id"], "day": d} for e in case["employees"] for d in e["off"]],
        "legs": [{"code": a["id"], "skill": a["skill"], "staff": a["employee"], "origin": flights[a["flight"]]["from"],
                  "destination": flights[a["flight"]]["to"], "dep": minutes(flights[a["flight"]]["dep"]),
                  "arr": minutes(flights[a["flight"]]["arr"]), "depDay": flights[a["flight"]]["dep"][:10],
                  "arrDay": flights[a["flight"]]["arr"][:10]} for a in case["assignments"]]}}


def difftest(build, count):
    grid = cases(count)
    original = run(["java", "-cp", (ROOT / ".scratch/oracle/classpath").read_text().strip(), "Driver"], grid)
    generated = run(["java", "-cp", (build / "classpath").read_text().strip(), "SppRunner"],
                    [{"scenario": "scoreRoster", "request": request(case)} for case in grid], "@RESULT ")
    fields = differences = 0
    for index, (wanted, raw) in enumerate(zip(original, generated, strict=True)):
        plan = raw["roster"]
        got = {}
        for name, (level, field, weight) in CONSTRAINTS.items():
            got[name] = [0, 0]
            got[name][level] = -weight * (plan[field] or 0)
        got["total"] = [-(plan["hard"] or 0), -(plan["soft"] or 0)]
        for name, score in wanted.items():
            fields += 1
            if [int(p) for p in score.split("/")] != got[name]:
                if differences < 6:
                    print(f"case {index} {name}: original={score}, S++={got[name]}")
                differences += 1
    seats = sum(len(c["assignments"]) for c in grid)
    print(f"roster: {len(grid)} rosters ({seats} assignments), {fields} compared scores, {differences} differences")
    return differences == 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, default=ROOT / ".scratch/spp")
    parser.add_argument("--count", type=int, default=COUNT)
    args = parser.parse_args()
    try:
        return 0 if difftest(args.build, args.count) else 1
    except subprocess.TimeoutExpired:
        print("roster: did not terminate within 900 s")
        return 2
    except RuntimeError as error:
        if "SppRunner failed" not in str(error) and "java failed" not in str(error):
            raise
        print(f"roster: S++ crashed: {str(error).splitlines()[-1][:120]}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
