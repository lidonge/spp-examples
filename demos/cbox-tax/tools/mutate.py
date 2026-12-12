#!/usr/bin/env python3
"""Compile independent hand mutants and require each to differ from the original."""
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
MUTANTS = [
    ("inclusive-round-tax", "split",
     "line.tax = line.taxableCents - taxableNet;",
     "line.tax = line.taxableCents * line.rateBps / (BASIS_POINTS + line.rateBps);"),
    ("oss-ignores-threshold", "supply",
     "supply.oss == Oss.BELOW", "supply.oss == Oss.ABOVE"),
    ("invoice-reverses-tie", "invoice",
     "peer.tieRank < item.tieRank", "peer.tieRank > item.tieRank"),
]


def main():
    source = ROOT / "spp"
    original = (source / "tax.spp").read_text()
    for name, unit, before, after in MUTANTS:
        if original.count(before) != 1:
            raise RuntimeError(f"{name}: mutation point is missing or ambiguous")
        scratch = ROOT / ".scratch" / "mutants" / name
        candidate = scratch / "source"
        candidate.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / "tax.app", candidate / "tax.app")
        (candidate / "tax.spp").write_text(original.replace(before, after))
        build = scratch / "build"
        subprocess.run([ROOT / "tools/build-spp.sh", candidate, build], cwd=ROOT, check=True)
        outcome = subprocess.run([ROOT / "tools/difftest.py", unit, "--build", build],
                                 cwd=ROOT, capture_output=True, text=True)
        summary = re.search(r"\b([1-9]\d*) differences", outcome.stdout)
        if outcome.returncode != 1 or summary is None:
            print(outcome.stdout, outcome.stderr, file=sys.stderr)
            raise RuntimeError(f"{name}: expected field differences from a compiled mutant")
        print(f"{name}: caught ({summary.group(1)} field differences)", flush=True)


if __name__ == "__main__":
    main()
