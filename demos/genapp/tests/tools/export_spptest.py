#!/usr/bin/env python3
"""Export the recorded, fingerprint-checked GENAPP scenario calls as native .spptest suites."""
import argparse
from itertools import islice
import json
from pathlib import Path

HEADER = "domain genapp;\napplication genappApplication;\n\n"
MAX_CALLS = 12
TESTS_PER_FILE = 35


def scalar(value):
    return json.dumps(value, ensure_ascii=False)


def literal(value, depth):
    if isinstance(value, dict) and value:
        indent = "    " * (depth + 1)
        fields = [f"{key} = {literal(item, depth + 1)};" for key, item in value.items() if item is not None]
        return "{\n" + indent + ("\n" + indent).join(fields) + "\n" + "    " * depth + "}"
    if isinstance(value, dict):
        return "{}"
    return scalar(value)


def assertions(call):
    for role, fields in call["response"].items():
        before = call["request"].get(role) or {}
        for field, value in fields.items():
            if value is not None and value != before.get(field):
                yield f"    expect reply.{role}.{field} == {scalar(value)};"


def test_block(name, calls):
    lines = [f"test {scalar(name)} scenario {calls[0]['scenario']} {{"]
    for index, call in enumerate(calls):
        head = "request" if index == 0 else f"request {call['scenario']}"
        request = {role: fields or {} for role, fields in call["request"].items()}
        lines.append(f"    {head} {literal(request, 1)};")
        lines.append("    expect accepted;")
        lines.extend(assertions(call))
    return "\n".join((*lines, "}", ""))


def groups(calls):
    for start in range(0, len(calls), MAX_CALLS):
        yield calls[start:start + MAX_CALLS]


def export(name, rows, prefix=""):
    inventory, blocks = {}, []
    for row in rows:
        entry = inventory[row["case"]] = {"tests": [], "omitted": []}
        if not row["calls"]:
            entry["omitted"].append("adapter completes without invoking an S++ scenario")
            continue
        for index, group in enumerate(groups(row["calls"]), start=1):
            label = f"{prefix}{row['case']}" + ("" if index == 1 else f"/part-{index}")
            block = test_block(label, group)
            if "    expect reply." not in block:
                entry["omitted"].append("no scenario output to check in this call group")
                continue
            entry["tests"].append(label)
            blocks.append(block)
    return inventory, blocks


def write(output, stem, blocks):
    iterator = iter(blocks)
    files = []
    for chunk in range(1, len(blocks) + 1):
        batch = list(islice(iterator, TESTS_PER_FILE))
        if not batch:
            break
        file = f"{stem}-{chunk:02}.spptest"
        (output / file).write_text(HEADER + "\n".join(batch))
        files.append(file)
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captures", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("inventory", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    inventory = {}
    for capture in sorted(args.captures.glob("*.json")):
        stem = capture.stem
        rows = json.loads(capture.read_text())
        entries, blocks = export(stem, rows)
        files = write(args.output, stem, blocks)
        scenarios = sorted({call["scenario"] for row in rows for call in row["calls"]})
        inventory[stem] = {"cases": len(rows), "calls": sum(len(row["calls"]) for row in rows),
                           "scenarios": scenarios, "files": files, "entries": entries}
    args.inventory.write_text(json.dumps(inventory, indent=2) + "\n")


if __name__ == "__main__":
    main()
