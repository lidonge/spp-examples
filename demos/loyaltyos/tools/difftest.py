#!/usr/bin/env python3
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "@RESULT "


def target(cases, classpath, guard=False):
    command = ["java", "-XX:ActiveProcessorCount=4", "-cp", classpath.read_text().strip(), "SppRunner"]
    if guard:
        command.append("--guard")
    with cases.open() as source, tempfile.TemporaryFile(dir=classpath.parent, mode="w+") as output:
        subprocess.run(command, cwd=ROOT, stdin=source, stdout=output, check=True,
                       env={**os.environ, "TZ": "UTC"})
        output.seek(0)
        return [json.loads(line[len(PREFIX):]) for line in output if line.startswith(PREFIX)]


def fields(old, new, path="result"):
    if isinstance(old, dict) and isinstance(new, dict):
        for key in sorted(old.keys() | new.keys()):
            if key not in old or key not in new:
                yield f"{path}.{key}", old.get(key, "<missing>"), new.get(key, "<missing>")
            else:
                yield from fields(old[key], new[key], f"{path}.{key}")
    elif isinstance(old, list) and isinstance(new, list):
        yield f"{path}.length", len(old), len(new)
        for index, (before, after) in enumerate(zip(old, new)):
            yield from fields(before, after, f"{path}[{index}]")
    else:
        yield path, old, new


def compare(cases, oracle, classpath):
    fixtures = [json.loads(line) for line in cases.read_text().splitlines()]
    original = [json.loads(line) for line in oracle.read_text().splitlines()]
    generated = target(cases, classpath)
    totals = Counter()
    mismatches = Counter()
    counts = Counter()
    for case, before, after in zip(fixtures, original, generated, strict=True):
        key = case["id"], case["unit"]
        if key != (before["id"], before["unit"]) or key != (after["id"], after["unit"]):
            raise ValueError(f"Expected {key}, got {before['id']} and {after['id']}")
        unit = case["unit"]
        counts[unit] += 1
        for path, expected, actual in fields(before["result"], after["result"]):
            totals[unit] += 1
            if expected != actual or (isinstance(expected, bool) != isinstance(actual, bool)):
                mismatches[unit] += 1
                if sum(mismatches.values()) <= 15:
                    print(f"{key[0]} {path}: original={expected!r} S++={actual!r}", file=sys.stderr)
    for unit, count in counts.items():
        print(f"{unit}: {count} cases, {totals[unit]} fields, {mismatches[unit]} differences")
    print(f"total: {sum(counts.values())} cases, {sum(totals.values())} fields, {sum(mismatches.values())} differences")
    return sum(mismatches.values())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("cases", type=Path)
    parser.add_argument("oracle", type=Path, nargs="?")
    parser.add_argument("--classpath", type=Path, default=ROOT / ".scratch/spp-build/classpath")
    parser.add_argument("--guard", action="store_true")
    args = parser.parse_args()
    if args.guard:
        expected = [{"guard": "QUANTUM_BOUND_REJECTED"}]
        actual = target(args.cases, args.classpath, guard=True)
        if actual != expected:
            raise ValueError(f"Expected one bound rejection, got {actual}")
        print("guard: upper-bound rejection preserved all opening positions")
        return 0
    if args.oracle is None:
        parser.error("oracle output is required for the comparison")
    return 1 if compare(args.cases, args.oracle, args.classpath) else 0


if __name__ == "__main__":
    sys.exit(main())
