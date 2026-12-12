#!/usr/bin/env python3
"""Run the original Traccar state processors and the generated S++ scenarios on the same case sequences."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "oracle"))
from cases import COUNT, cases

SCENARIO = {"overspeed": "overspeedEvents", "motion": "motionEvents"}
TYPE = {"MOVING": "deviceMoving", "STOPPED": "deviceStopped", "OVERSPEED": "deviceOverspeed"}
IGNITION = {None: "UNKNOWN", True: "ON", False: "OFF"}


def run(command, rows, prefix=""):
    payload = "".join(json.dumps(row) + "\n" for row in rows)
    process = subprocess.run(command, cwd=ROOT, input=payload, capture_output=True, text=True, timeout=120)
    if process.returncode:
        raise RuntimeError(f"{command[0]} failed ({process.returncode})\n{process.stderr[-6000:]}")
    records = [json.loads(line[len(prefix):]) for line in process.stdout.splitlines() if line.startswith(prefix)]
    if len(records) != len(rows):
        raise RuntimeError(f"{command[0]} returned {len(records)} records for {len(rows)} inputs")
    return records


def request(case):
    body = {key: value for key, value in case.items() if key not in ("unit", "steps")}
    body["steps"] = [{**step, "ignition": IGNITION[step.get("ignition")]} for step in case["steps"]]
    return {case["unit"]: body}


def project(case, output):
    """The processors' output shape, rebuilt from the S++ facts (absent numbers read as 0)."""
    if "_rejected" in output:
        raise RuntimeError(f"S++ rejected a fixture: {output['_rejected']}")
    unit = case["unit"]
    facts = output[unit]
    events = []
    for alert in facts.get("events") or []:
        event = {"step": alert.get("step") or 0, "type": TYPE[alert["kind"]],
                 "positionId": alert.get("positionId") or 0, "time": alert.get("time") or 0}
        if unit == "overspeed":
            event |= {"speed": alert.get("speed") or 0, "limit": alert.get("limit") or 0,
                      "geofenceId": alert.get("geofenceId") or 0}
        events.append(event)
    since = facts.get("since") or 0 if facts.get("timed") or False else -1
    if unit == "overspeed":
        return {"events": events, "over": facts.get("over") or False, "since": since,
                "geofenceId": facts.get("fenceId") or 0}
    return {"events": events, "streak": facts.get("streak") or False, "moving": facts.get("moving") or False,
            "positionId": facts.get("positionId") or 0, "since": since, "distance": facts.get("distance") or 0}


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
    classpath = (ROOT / ".scratch/oracle-classpath").read_text().strip()
    original = run(["java", "-cp", classpath, "Oracle"], grid)
    requests = [{"scenario": SCENARIO[unit], "request": request(case)} for case in grid]
    generated = run(["java", "-cp", (build / "classpath").read_text().strip(), "SppRunner"], requests, "@RESULT ")
    fields = differences = 0
    for index, (case, expected, raw) in enumerate(zip(grid, original, generated, strict=True)):
        for path, wanted, got in compare(expected, project(case, raw)):
            fields += 1
            if wanted != got:
                if differences < 4:
                    print(f"{unit} case {index} {path}: original={wanted!r}, S++={got!r}")
                differences += 1
    events = sum(len(record["events"]) for record in original)
    print(f"{unit}: {len(grid)} cases, {events} events, {fields} fields, {differences} differences")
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
            print(f"{unit}: S++ did not terminate within 120 s")
            return 2
        except RuntimeError as error:
            if "java failed" not in str(error):
                raise
            print(f"{unit}: S++ crashed: {str(error).splitlines()[-1][:120]}")
            return 2
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
