#!/usr/bin/env python3
"""Compare the canonical results field by field, including presence of bin/lot rows."""

import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "oracle"))
from cases import UNITS, generate


def run(path, data, log, prefix=""):
    with log.open("w") as errors:
        proc = subprocess.run([str(ROOT / path)], cwd=ROOT, input=data, text=True,
                              stdout=subprocess.PIPE, stderr=errors)
    if proc.returncode:
        details = log.read_text()
        raise RuntimeError(f"{path} exited {proc.returncode}\n{details[:6000]}\n"
                           f"See {log} for stderr and stack traces.")
    return [json.loads(line[len(prefix):]) for line in proc.stdout.splitlines() if line.startswith(prefix)]


def compare(expected, actual, path=""):
    if isinstance(expected, dict) and isinstance(actual, dict):
        for key in sorted(expected.keys() | actual.keys()):
            field = f"{path}.{key}" if path else key
            if key in expected and key in actual:
                yield from compare(expected[key], actual[key], field)
            else:
                yield field, expected.get(key, "<missing>"), actual.get(key, "<missing>")
    elif isinstance(expected, list) and isinstance(actual, list):
        if len(expected) != len(actual):
            yield f"{path}.length", len(expected), len(actual)
        for index, (left, right) in enumerate(zip(expected, actual)):
            yield from compare(left, right, f"{path}[{index}]")
    else:
        yield path, expected, actual


def difftest(unit, count, root):
    root.mkdir(parents=True, exist_ok=True)
    data = "".join(json.dumps(case, separators=(",", ":")) + "\n" for case in generate(unit, count))
    expected = run("tools/run-oracle.sh", data, root / f"{unit}-oracle.log")
    actual = run("tools/run-spp.sh", data, root / f"{unit}-spp.log", "@RESULT ")
    if len(expected) != count or len(actual) != count:
        raise RuntimeError(f"{unit}: expected {count} results from each runner, got {len(expected)} and {len(actual)}")
    fields = differences = 0
    for index, (left, right) in enumerate(zip(expected, actual), 1):
        for field, a, b in compare(left, right):
            fields += 1
            if a != b or type(a) is not type(b):
                differences += 1
                if differences <= 5:
                    print(f"{unit} case {index} {field}: oracle={a!r} S++={b!r}", flush=True)
    print(f"{unit}: {count} cases, {fields} fields, {differences} differences", flush=True)
    return differences


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("unit", choices=(*UNITS, "all"), nargs="?", default="all")
    parser.add_argument("--count", type=int, default=1200)
    parser.add_argument("--logs", type=Path, default=ROOT / ".scratch" / "difftest")
    args = parser.parse_args()
    if args.count <= 0:
        parser.error("--count must be positive")
    try:
        units = UNITS if args.unit == "all" else (args.unit,)
        return int(sum(difftest(unit, args.count, args.logs) for unit in units) > 0)
    except RuntimeError as error:
        print(error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
