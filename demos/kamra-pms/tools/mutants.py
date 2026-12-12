#!/usr/bin/env python3
"""Require each compiled hand mutant to change an oracle-compared field."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

from difftest import ROOT

MUTANTS = (
    ("inventory", "checkout-counted",
     "bucket.night < booking.departure", "bucket.night <= booking.departure"),
    ("inventory", "one-room-transfer",
     "bucket.free -> bucket.committed : stay.requested;", "bucket.free -> bucket.committed : 1;"),
    ("pricing", "percent-plan-reversed",
     "subtotal *= 1 + quote.planValue / 100;", "subtotal *= 1 - quote.planValue / 100;"),
    ("cancellation", "free-window-inclusive",
     "cancel.daysBefore < cancel.freeDays", "cancel.daysBefore <= cancel.freeDays"),
    ("cancellation", "nonrefundable-99",
     "cancel.chargePercent = 100;", "cancel.chargePercent = 99;"),
    ("folio", "closed-adjustment-replaced",
     "folio.adjustment = folio.savedAdjustment;", "folio.adjustment = 0;"),
)


def mutate(unit, name, original, replacement):
    directory = ROOT / ".scratch/mutants" / name
    fragments = directory / "spp"
    fragments.mkdir(parents=True, exist_ok=True)
    for path in (ROOT / "spp").glob("*.spp"):
        content = path.read_text()
        if path.stem == unit:
            if content.count(original) != 1:
                raise ValueError(f"{name}: expected exactly one mutation site")
            content = content.replace(original, replacement)
        (fragments / path.name).write_text(content)

    build_dir = directory / "build"
    env = dict(os.environ, BUILD_DIR=str(build_dir))
    build = subprocess.run(
        [str(ROOT / "tools/build-spp.sh"), str(fragments)],
        env=env, capture_output=True, text=True,
    )
    if build.returncode:
        print(build.stdout + build.stderr, file=sys.stderr)
        raise RuntimeError(f"{name}: mutant did not compile")

    report = directory / "report.json"
    result = subprocess.run(
        [str(ROOT / "tools/difftest.py"), unit, "--build-dir", str(build_dir), "--report", str(report)],
        capture_output=True, text=True,
    )
    if result.returncode != 1 or not report.is_file():
        print(result.stdout + result.stderr, file=sys.stderr)
        raise AssertionError(f"{name}: expected a difftest failure with named field differences")
    data, = json.loads(report.read_text())
    if not data["differing_cases"]:
        raise AssertionError(f"{name}: mutant was not caught")
    data.pop("examples")
    data["mutant"] = name
    print(f"{name}: caught in {data['differing_cases']}/{data['cases']} cases", flush=True)
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    reports = [mutate(*mutant) for mutant in MUTANTS]
    if args.report:
        args.report.write_text(json.dumps(reports, indent=2) + "\n")


if __name__ == "__main__":
    main()
