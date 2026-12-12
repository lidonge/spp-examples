#!/usr/bin/env python3
"""Run the original py3dbp Packer and the generated S++ scenario on the same cases."""
import argparse
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "oracle"))
from cases import COUNT, cases


def run(command, rows, prefix=""):
    payload = "".join(json.dumps(row) + "\n" for row in rows)
    process = subprocess.run(command, cwd=ROOT, input=payload, capture_output=True, text=True, timeout=300)
    if process.returncode:
        raise RuntimeError(f"{command[0]} failed ({process.returncode})\n{process.stderr[-6000:]}")
    records = [json.loads(line[len(prefix):], parse_float=Decimal) for line in process.stdout.splitlines()
               if line.startswith(prefix)]
    if len(records) != len(rows):
        raise RuntimeError(f"{command[0]} returned {len(records)} records for {len(rows)} inputs")
    return records


def request(case):
    dims = ("width", "height", "depth")
    pack = {"pivot": {"x": "0", "y": "0", "z": "0"}, "places": case["places"], "biggerFirst": case["biggerFirst"], "distribute": case["distribute"],
            "crates": [{"name": b["name"], "placed": [], "unfit": [], "load": "0", **{k: b[k] for k in dims}, "maxWeight": b["maxWeight"]}
                       for b in case["bins"]],
            "parcels": [{"name": i["name"], **{k: i[k] for k in dims}, "weight": i["weight"], "x": "0", "y": "0", "z": "0"}
                        for i in case["items"]]}
    return {"pack": pack}


def project(output):
    if "_rejected" in output:
        raise RuntimeError(f"S++ rejected a fixture: {output[_rejected]}")
    pack = output["pack"]
    return {"crates": [{"name": c["name"],
                        "placed": [{"name": p["name"], "x": p["x"], "y": p["y"], "z": p["z"], "rotation": p["rotation"]}
                                   for p in c.get("placed") or []],
                        "unfit": [p["name"] for p in c.get("unfit") or []]} for c in pack["orderedCrates"]]}


def normal(value):
    if isinstance(value, dict):
        return {k: normal(v) for k, v in value.items()}
    if isinstance(value, list):
        return [normal(v) for v in value]
    return Decimal(value) if isinstance(value, (str, float)) and not isinstance(value, bool) and numeric(value) else value


def numeric(value):
    try:
        Decimal(str(value))
        return True
    except Exception:
        return False


def compare(expected, actual, path=""):
    if isinstance(expected, dict) and isinstance(actual, dict) and expected.keys() == actual.keys():
        for key in expected:
            yield from compare(expected[key], actual[key], f"{path}.{key}")
    elif isinstance(expected, list) and isinstance(actual, list) and len(expected) == len(actual):
        for index, (wanted, got) in enumerate(zip(expected, actual, strict=True)):
            yield from compare(wanted, got, f"{path}[{index}]")
    else:
        yield path, expected, actual


def numbers(tree):
    """Decimal text in the oracle output (positions) becomes numbers; names stay text."""
    if isinstance(tree, dict):
        return {k: (Decimal(v) if k in ("x", "y", "z") else numbers(v)) for k, v in tree.items()}
    if isinstance(tree, list):
        return [numbers(v) for v in tree]
    return tree


def difftest(build, count):
    grid = list(cases("pack", count))
    original = run(["python3", "-I", "oracle/original.py"], grid)
    requests = [{"scenario": "packParcels", "request": request(case)} for case in grid]
    generated = run(["java", "-cp", (build / "classpath").read_text().strip(), "SppRunner"], requests, "@RESULT ")
    fields = differences = 0
    placed = unfit = 0
    for index, (case, expected, raw) in enumerate(zip(grid, original, generated, strict=True)):
        wanted_tree = numbers(expected)
        for crate in wanted_tree["crates"]:
            placed += len(crate["placed"])
            unfit += len(crate["unfit"])
        for path, wanted, got in compare(wanted_tree, project(raw)):
            fields += 1
            if wanted != got:
                if differences < 4:
                    print(f"case {index} {path}: original={wanted!r}, S++={got!r}")
                differences += 1
    print(f"pack: {len(grid)} cases, {fields} fields ({placed} placements, {unfit} unfitted), {differences} differences")
    return differences == 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("unit", nargs="?", choices=["pack"])
    parser.add_argument("--build", type=Path, default=ROOT / ".scratch/spp")
    parser.add_argument("--count", type=int, default=COUNT)
    args = parser.parse_args()
    try:
        passed = difftest(args.build, args.count)
    except subprocess.TimeoutExpired:
        print("pack: S++ did not terminate within 300 s")
        return 2
    except RuntimeError as error:
        if "java failed" not in str(error) and "rejected a fixture" not in str(error):
            raise
        print(f"pack: S++ crashed: {str(error).splitlines()[-1][:120]}")
        return 2
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
