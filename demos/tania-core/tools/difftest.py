#!/usr/bin/env python3
"""Replay each sequence on the original Tania Crop (Go) and on the generated S++ scenarios, step by step."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "oracle"))
from cases import COUNT, UNITS, cases

KIND = {"SEEDING": "SEEDING", "GROWING": "GROWING"}
CONTAINER = {"TRAY": "TRAY", "POT": "POT"}
CROP = {"SEEDING": "SEEDING", "GROWING": "GROWING"}
UNIT = {"Kg": "KG", "Gr": "GR"}


class Sepp:
    """One long-lived S++ runner process: a request line in, one result line out."""

    def __init__(self, build):
        classpath = (build / "classpath").read_text().strip()
        self.process = subprocess.Popen(["java", "-cp", classpath, "SppRunner"], cwd=ROOT, text=True,
                                        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=open(ROOT / ".scratch/runner.err", "w"))

    def call(self, scenario, request):
        self.process.stdin.write(json.dumps({"scenario": scenario, "request": request}) + "\n")
        self.process.stdin.flush()
        while True:
            line = self.process.stdout.readline()
            if not line:
                raise RuntimeError("java failed: S++ runner stopped")
            if line.startswith("@RESULT "):
                return json.loads(line[8:])

    def close(self):
        self.process.stdin.close()
        self.process.wait()


def snapshot(plots, status):
    """The oracle's state shape from the S++ plots (harvest / trash lists compared by source area)."""
    count = lambda row, field: row.get(field) or 0
    initial = next(p for p in plots if p["initial"])
    return {
        "status": status,
        "initial": {"area": initial["area"], "initial": initial["seeded"], "current": count(initial, "qty")},
        "moved": [{"area": p["area"], "source": p["source"], "initial": p["seeded"], "current": count(p, "qty")}
                  for p in plots if not p["initial"]],
        "harvest": [{"source": p["area"], "qty": count(p, "harvested"), "grams": float(p["grams"] or 0)}
                    for p in plots if p.get("reaped")],
        "trash": [{"source": p["area"], "qty": count(p, "dumped")} for p in plots if p.get("discarded")],
    }


def canonical(state):
    """Harvest and trash lists are keyed by source area; their insertion order is not kept by S++."""
    ordered = dict(state)
    ordered["harvest"] = sorted(state["harvest"], key=lambda row: row["source"])
    ordered["trash"] = sorted(state["trash"], key=lambda row: row["source"])
    return ordered


def replay(case, number, sepp):
    prefix = f"c{number}/"
    name = lambda area: prefix + area
    areas = [{"uid": name(a), "kind": KIND.get(t, "OTHER")} for a, t in case["areas"].items()]
    create = case["create"]
    steps = []
    sow = sepp.call("sowBatch", {"seeding": {
        "kind": CROP.get(create["type"], "OTHER"), "quantity": create["qty"],
        "container": CONTAINER.get(create["container"], "OTHER"), "cell": create["cell"]}})
    result = {"create": sow.get("_rejected")}
    if sow.get("_rejected") or not case["ops"]:
        return result
    if create["area"] == "X":
        raise RuntimeError("fixture creates a batch in an unknown area")
    plots = [{"area": name(create["area"]), "initial": True, "seeded": create["qty"], "qty": create["qty"],
              "harvested": 0, "dumped": 0, "grams": 0}]
    status = "ACTIVE"
    result["start"] = snapshot(plots, status)
    for step in case["ops"]:
        if step["op"] == "move":
            scenario, request = "moveCrop", {"shift": {"from": name(step["from"]), "to": name(step["to"]),
                                                       "quantity": step["qty"]}}
        elif step["op"] == "harvest":
            scenario, request = "harvestCrop", {"harvest": {
                "area": name(step["area"]), "type": step["type"] if step["type"] in ("ALL", "PARTIAL") else "OTHER",
                "produced": step["produced"], "unit": UNIT.get(step["unit"], "OTHER")}}
        else:
            scenario, request = "dumpCrop", {"dump": {"area": name(step["area"]), "quantity": step["qty"]}}
        request.update(plots=plots) if step["op"] == "dump" else request.update(areas=areas, plots=plots)
        output = sepp.call(scenario, request)
        if output.get("_rejected") is None:
            plots = output["plots"]
            for plot in plots:       # a row opened by moveCrop stores no grams yet; see README (decimal += on a null)
                plot["grams"] = plot["grams"] or 0
            status = (output.get("harvest") or output.get("dump") or {}).get("status") or status
        steps.append({"error": output.get("_rejected"), "state": snapshot(plots, status)})
    result["steps"] = steps
    return result


def strip(value, prefix):
    if isinstance(value, dict):
        return {k: strip(v, prefix) for k, v in value.items()}
    if isinstance(value, list):
        return [strip(v, prefix) for v in value]
    if isinstance(value, str) and value.startswith(prefix):
        return value[len(prefix):]
    return value


def compare(expected, actual, path=""):
    if isinstance(expected, dict) and isinstance(actual, dict) and expected.keys() == actual.keys():
        for key in expected:
            yield from compare(expected[key], actual[key], f"{path}.{key}")
    elif isinstance(expected, list) and isinstance(actual, list) and len(expected) == len(actual):
        for index, (wanted, got) in enumerate(zip(expected, actual, strict=True)):
            yield from compare(wanted, got, f"{path}[{index}]")
    else:
        yield path, expected, actual


def normalise(result):
    for holder in [result.get("start")] + [s["state"] for s in result.get("steps", [])]:
        if holder:
            holder.update(canonical(holder))
    return result


def difftest(unit, build, count):
    grid = list(cases(unit, count))
    payload = "".join(json.dumps(case) + "\n" for case in grid)
    process = subprocess.run([str(ROOT / ".scratch/oracle-bin")], input=payload, capture_output=True, text=True, timeout=300)
    if process.returncode:
        raise RuntimeError(f"oracle failed\n{process.stderr[-3000:]}")
    original = [json.loads(line) for line in process.stdout.splitlines()]
    sepp = Sepp(build)
    fields = differences = steps = 0
    try:
        for index, (case, wanted) in enumerate(zip(grid, original, strict=True)):
            got = strip(replay(case, index, sepp), f"c{index}/")
            wanted = dict(wanted)
            if unit == "sow" or wanted.get("create") is not None:
                wanted = {"create": wanted.get("create")}
                got = {"create": got.get("create")}
            steps += len(wanted.get("steps", [])) or 1
            for path, left, right in compare(normalise(wanted), normalise(got)):
                fields += 1
                if left != right:
                    if differences < 4:
                        print(f"{unit} case {index} {path}: original={left!r}, S++={right!r}; input={json.dumps(case)}")
                    differences += 1
    finally:
        sepp.close()
    print(f"{unit}: {len(grid)} cases, {steps} steps, {fields} compared fields, {differences} differences")
    return differences == 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("unit", nargs="?", choices=UNITS)
    parser.add_argument("--build", type=Path, default=ROOT / ".scratch/spp")
    parser.add_argument("--count", type=int, default=COUNT)
    args = parser.parse_args()
    passed = True
    for unit in [args.unit] if args.unit else UNITS:
        try:
            passed = difftest(unit, args.build, args.count) and passed
        except RuntimeError as error:
            if "java failed" not in str(error):
                raise
            print(f"{unit}: S++ crashed")
            return 2
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
