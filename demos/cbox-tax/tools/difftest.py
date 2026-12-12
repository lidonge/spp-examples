#!/usr/bin/env python3
"""Run the original and generated scenario on the same requests."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "oracle"))
from cases import COUNT, cases

UNITS = {"split": ("runSplit", "line"), "supply": ("runSupply", "supply"),
         "invoice": ("runInvoice", "invoice")}
AMOUNTS = ("net", "tax", "gross")
ASSESSMENT = AMOUNTS + ("place", "treatment", "band", "rateBps")


def run(command, rows, prefix=""):
    payload = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows)
    process = subprocess.run(command, cwd=ROOT, input=payload, capture_output=True, text=True)
    if process.returncode:
        raise RuntimeError(f"{command[0]} failed ({process.returncode})\n{process.stderr[-6000:]}")
    records = [json.loads(line[len(prefix):]) for line in process.stdout.splitlines() if line.startswith(prefix)]
    if len(records) != len(rows):
        raise RuntimeError(f"{command[0]} returned {len(records)} records for {len(rows)} inputs")
    return records


def pick(record, keys):
    return {key: record[key] for key in keys}


def project(unit, output):
    _, participant = UNITS[unit]
    if "_rejected" in output:
        raise RuntimeError(f"S++ rejected a fixture: {output['_rejected']}")
    record = output[participant]
    if unit == "split":
        return pick(record, AMOUNTS)
    if unit == "supply":
        line = record["line"]
        if line["treatment"] == "MISSING_RATE":
            return {"treatment": line["treatment"]}
        return pick(line, ASSESSMENT)
    return pick(record, AMOUNTS) | {"lines": [pick(line, ASSESSMENT + ("key",)) for line in record["lines"]]}


def compare(expected, actual, path=""):
    """Yield one leaf comparison per field and fail on structural changes."""
    if isinstance(expected, dict) and isinstance(actual, dict) and expected.keys() == actual.keys():
        for key in expected:
            yield from compare(expected[key], actual[key], f"{path}.{key}")
    elif isinstance(expected, list) and isinstance(actual, list) and len(expected) == len(actual):
        for index, (wanted, got) in enumerate(zip(expected, actual, strict=True)):
            yield from compare(wanted, got, f"{path}[{index}]")
    else:
        yield path, expected, actual


def valid_amounts(unit, case, result):
    if unit == "supply" and result["treatment"] == "MISSING_RATE":
        return True
    if unit == "invoice":
        if any(result[field] != sum(line[field] for line in result["lines"]) for field in AMOUNTS):
            return False
        pairs = zip(case["input"]["lines"], result["lines"], strict=True)
    else:
        record = case["input"]["line"] if unit == "supply" else case["input"]
        pairs = [(record, result)]
    for record, assessment in pairs:
        if assessment["net"] + assessment["tax"] != assessment["gross"]:
            return False
        # Cbox drops already computed tax from gross when a valid certificate overrides the rate.
        if unit == "supply" and assessment["treatment"] == "EXEMPT" and assessment["band"] is None:
            continue
        locked = "gross" if record["pricing"] == "INCLUSIVE" else "net"
        if record["priceCents"] != assessment[locked]:
            return False
    return True


def difftest(unit, build, count):
    grid = list(cases(unit, count))
    if len(grid) != count:
        raise RuntimeError(f"{unit}: only {len(grid)} fixtures for requested {count}")
    php = os.environ.get("PHP_BIN", str(ROOT / ".scratch/php"))
    original = run([php, "oracle/original.php"], grid)
    scenario, participant = UNITS[unit]
    requests = []
    for case in grid:
        request = {participant: case["input"]}
        if unit != "split":
            request["rateBook"] = {"rows": case["rates"]}
        requests.append({"scenario": scenario, "request": request})
    generated = run(["java", "-cp", (build / "classpath").read_text().strip(), "SppRunner"], requests, "@RESULT ")
    fields = differences = invalid = 0
    for index, (case, expected, raw) in enumerate(zip(grid, original, generated, strict=True)):
        actual = project(unit, raw)
        for path, wanted, got in compare(expected, actual):
            fields += 1
            if wanted != got:
                if differences < 4:
                    print(f"{unit} case {index} {path}: original={wanted!r}, S++={got!r}; input={case['input']}")
                differences += 1
        if not valid_amounts(unit, case, actual):
            if invalid < 2:
                print(f"{unit} case {index}: amount invariant failed; output={actual}")
            invalid += 1
    print(f"{unit}: {len(grid)} cases, {fields} fields, {differences} differences, {invalid} amount invariant failures")
    return differences == 0 and invalid == 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("unit", nargs="?", choices=UNITS)
    parser.add_argument("--build", type=Path, default=ROOT / ".scratch/spp")
    parser.add_argument("--count", type=int, default=COUNT)
    args = parser.parse_args()
    if args.count < 1:
        parser.error("--count must be positive")
    passed = True
    for unit in [args.unit] if args.unit else UNITS:
        passed = difftest(unit, args.build, args.count) and passed
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
