#!/usr/bin/env python3
"""Run the original sensor classes and the generated S++ scenarios on the same cases."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "oracle"))
from cases import COUNT, cases

SCENARIO = {"schedule": "collectionDates", "next": "nextCollection"}


def run(command, rows, prefix=""):
    payload = "".join(json.dumps(row) + "\n" for row in rows)
    process = subprocess.run(command, cwd=ROOT, input=payload, capture_output=True, text=True, timeout=60)
    if process.returncode:
        raise RuntimeError(f"{command[0]} failed ({process.returncode})\n{process.stderr[-6000:]}")
    records = [json.loads(line[len(prefix):]) for line in process.stdout.splitlines() if line.startswith(prefix)]
    if len(records) != len(rows):
        raise RuntimeError(f"{command[0]} returned {len(records)} records for {len(rows)} inputs")
    return records


def request(case):
    """The same case in S++ terms: enum members upper case, weekdays as pickups."""
    if case["unit"] == "next":
        upcoming = {"dates": [{"day": d} for d in case["dates"]], "today": case["today"], "nowSec": case["nowSec"]}
        stamp = case.get("expireAfter") or "00:00:00"
        h, m, s = map(int, stamp.split(":"))
        upcoming["expireSec"] = h * 3600 + m * 60 + s
        last = case.get("lastCollection")
        if last:
            upcoming["lastDate"], upcoming["lastSec"] = last["date"], last["sec"]
        return {"upcoming": upcoming}
    schedule = {"frequency": case["frequency"].upper().replace("-", "_"), "from": case["from"], "to": case["to"]}
    schedule["days"] = [{"day": d.upper()} for d in case.get("days", [])]
    for key in ("period", "firstWeek", "firstDate", "orders", "forceWeek", "date"):
        if key in case:
            schedule["monthDay" if key == "date" else key] = case[key]
    for key in ("firstMonth", "lastMonth"):
        if key in case:
            schedule[key] = case[key].upper()
    return {"schedule": schedule}


def project(case, output):
    if "_rejected" in output:
        raise RuntimeError(f"S++ rejected a fixture: {output['_rejected']}")
    if case["unit"] == "schedule":
        return {"dates": [slot["day"] for slot in output["schedule"].get("slots") or []]}
    upcoming = output["upcoming"]
    found = upcoming.get("next")
    return {"next": found, "days": upcoming.get("daysLeft") if found else None}


def compare(expected, actual, path=""):
    if isinstance(expected, dict) and isinstance(actual, dict) and expected.keys() == actual.keys():
        for key in expected:
            yield from compare(expected[key], actual[key], f"{path}.{key}")
    elif isinstance(expected, list) and isinstance(actual, list) and len(expected) == len(actual):
        for index, (wanted, got) in enumerate(zip(expected, actual, strict=True)):
            yield from compare(wanted, got, f"{path}[{index}]")
    else:
        yield path, expected, actual


def difftest(unit, build, count):
    grid = list(cases(unit, count))
    original = run(["python3", "-I", "oracle/original.py"], grid)
    requests = [{"scenario": SCENARIO[unit], "request": request(case)} for case in grid]
    generated = run(["java", "-cp", (build / "classpath").read_text().strip(), "SppRunner"], requests, "@RESULT ")
    fields = differences = 0
    for index, (case, expected, raw) in enumerate(zip(grid, original, generated, strict=True)):
        for path, wanted, got in compare(expected, project(case, raw)):
            fields += 1
            if wanted != got:
                if differences < 4:
                    print(f"{unit} case {index} {path}: original={wanted!r}, S++={got!r}; input={case}")
                differences += 1
    print(f"{unit}: {len(grid)} cases, {fields} fields, {differences} differences")
    return differences == 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("unit", nargs="?", choices=SCENARIO)
    parser.add_argument("--build", type=Path, default=ROOT / ".scratch/spp")
    parser.add_argument("--count", type=int, default=COUNT)
    args = parser.parse_args()
    passed = True
    for unit in [args.unit] if args.unit else SCENARIO:
        try:
            passed = difftest(unit, args.build, args.count) and passed
        except subprocess.TimeoutExpired:
            print(f"{unit}: S++ did not terminate within 60 s")
            return 2
        except RuntimeError as error:
            if "java failed" not in str(error) and "rejected a fixture" not in str(error):
                raise
            print(f"{unit}: S++ crashed: {str(error).splitlines()[-1][:120]}")
            return 2
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
