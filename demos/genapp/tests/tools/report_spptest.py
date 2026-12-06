#!/usr/bin/env python3
"""Run each program's suites separately and tabulate the Basic functional results."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent


def run(files):
    with tempfile.TemporaryDirectory() as scratch:
        for file in files:
            shutil.copyfile(file, Path(scratch) / file.name)
        proc = subprocess.run([str(HERE.parent / "run-spptest.sh"), scratch], text=True,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    match = re.search(r"S\+\+ tests: (\d+) passed, (\d+) failed, (\d+) skipped", proc.stdout)
    if not match:
        raise RuntimeError(proc.stdout[-2000:])
    return tuple(map(int, match.groups())) + (proc.returncode,)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("suites", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    inventory = json.loads(args.inventory.read_text())
    results = {}
    for name, entry in inventory.items():
        passed, failed, skipped, status = run([args.suites / file for file in entry["files"]])
        results[name] = {"cases": entry["cases"], "calls": entry["calls"], "files": len(entry["files"]),
                         "passed": passed, "failed": failed, "skipped": skipped, "exit": status}
        print(name, results[name], flush=True)
    args.output.write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
