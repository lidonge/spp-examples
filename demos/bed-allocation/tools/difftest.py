#!/usr/bin/env python3
"""Score bed plans with the unmodified upstream constraint provider (Timefold) and with the generated S++, and compare."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "oracle"))
from cases import COUNT, cases

#   constraint -> (name in the S++ result, level of the score: 0 hard, 1 medium, 2 soft)
CONSTRAINTS = {"sameBed": 0, "femaleInMaleRoom": 0, "maleInFemaleRoom": 0, "differentGender": 0, "minimumAge": 0, "maximumAge": 0,
               "requiredEquipment": 0, "unassigned": 1, "preferredCapacity": 2, "specialty": 2, "specialtyPriority": 2,
               "preferredEquipment": 2}


def run(command, rows, prefix=""):
    payload = "".join(json.dumps(row) + "\n" for row in rows)
    process = subprocess.run(command, cwd=ROOT, input=payload, capture_output=True, text=True, timeout=900)
    if process.returncode:
        raise RuntimeError(f"{command[0]} failed ({process.returncode})\n{process.stderr[-6000:]}")
    records = [json.loads(line[len(prefix):]) for line in process.stdout.splitlines() if line.startswith(prefix)]
    if len(records) != len(rows):
        raise RuntimeError(f"{command[0]} returned {len(records)} records for {len(rows)} inputs")
    return records


def request(case):
    plan = {"depts": [], "skills": [], "rooms": [], "fittings": [], "beds": [], "needs": [], "stays": []}
    for d in case["departments"]:
        plan["depts"].append({"code": d["id"], "hasMin": d["minimumAge"] is not None, "minAge": d["minimumAge"] or 0,
                              "hasMax": d["maximumAge"] is not None, "maxAge": d["maximumAge"] or 0})
        plan["skills"] += [{"dept": d["id"], "name": name, "priority": p} for name, p in d["specialties"].items()]
    for r in case["rooms"]:
        plan["rooms"].append({"code": r["id"], "dept": r["department"], "capacity": r["capacity"], "limit": r["limitation"]})
        plan["fittings"] += [{"room": r["id"], "name": name} for name in r["equipments"]]
    plan["beds"] = [{"code": b["id"], "room": b["room"]} for b in case["beds"]]
    for s in case["stays"]:
        plan["stays"].append({"code": s["id"], "gender": s["gender"], "age": s["age"], "hasPreferred": s["preferredCapacity"] is not None,
                              "preferredCapacity": s["preferredCapacity"] or 0, "arrival": s["arrival"], "departure": s["departure"],
                              "specialty": s["specialty"], "bed": s["bed"]})
        plan["needs"] += [{"stay": s["id"], "name": name, "required": True} for name in s["required"]]
        plan["needs"] += [{"stay": s["id"], "name": name, "required": False} for name in s["preferred"]]
    return {"plan": plan}


def difftest(build, count):
    grid = cases(count)
    original = run(["java", "-cp", (ROOT / ".scratch/oracle/classpath").read_text().strip(), "Driver"], grid)
    generated = run(["java", "-cp", (build / "classpath").read_text().strip(), "SppRunner"],
                    [{"scenario": "scoreBeds", "request": request(case)} for case in grid], "@RESULT ")
    fields = differences = 0
    for index, (wanted, raw) in enumerate(zip(original, generated, strict=True)):
        plan = raw["plan"]
        got = {name: [0, 0, 0] for name in CONSTRAINTS}
        for name, level in CONSTRAINTS.items():
            got[name][level] = -(plan[name] or 0)
        got["total"] = [-(plan["hard"] or 0), -(plan["medium"] or 0), -(plan["soft"] or 0)]
        for name, score in wanted.items():
            fields += 1
            if [int(p) for p in score.split("/")] != got[name]:
                if differences < 6:
                    print(f"case {index} {name}: original={score}, S++={got[name]}")
                differences += 1
    stays = sum(len(c["stays"]) for c in grid)
    print(f"bedplan: {len(grid)} plans ({stays} stays), {fields} compared scores, {differences} differences")
    return differences == 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, default=ROOT / ".scratch/spp")
    parser.add_argument("--count", type=int, default=COUNT)
    args = parser.parse_args()
    try:
        return 0 if difftest(args.build, args.count) else 1
    except subprocess.TimeoutExpired:
        print("bedplan: did not terminate within 900 s")
        return 2
    except RuntimeError as error:
        if "SppRunner failed" not in str(error) and "java failed" not in str(error):
            raise
        print(f"bedplan: S++ crashed: {str(error).splitlines()[-1][:120]}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
