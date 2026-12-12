#!/usr/bin/env python3
"""Compile each hand mutant in isolation and require an observed semantic mismatch."""
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
MUTATIONS = [
    ("rating", "rating.premium < rating.minimumMinor", "rating.premium < 0", "ignore product minimum"),
    ("endorsement", "long replacementStart = max(row.validFrom, endorsement.effective);",
     "long replacementStart = row.validFrom;", "prorate from the original start"),
    ("claim", "min(claimCase.claimedMinor, claimCase.limitMinor) - claimCase.deductibleMinor",
     "min(claimCase.claimedMinor, claimCase.limitMinor)", "ignore deductible"),
]


def main():
    for unit, original, mutant, description in MUTATIONS:
        build = ROOT / ".scratch" / f"mutant-{unit}"
        build.mkdir(parents=True, exist_ok=True)
        source = (ROOT / "spp" / f"{unit}.spp").read_text()
        if source.count(original) != 1:
            raise RuntimeError(f"{unit} mutation must match exactly once")
        changed = build / f"{unit}.spp"
        changed.write_text(source.replace(original, mutant, 1))
        subprocess.run(["tools/build-spp.sh", unit, str(changed), str(build)], cwd=ROOT, check=True)
        result = subprocess.run(
            ["tools/difftest.py", unit, "--build", str(build), "--count", "120"],
            cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        summary = re.search(r"^.* differences=([1-9]\d*) cases_with_differences=[1-9]\d*$", result.stdout, re.MULTILINE)
        if result.returncode != 1 or not summary:
            print(result.stdout + result.stderr, file=sys.stderr)
            raise RuntimeError(f"no semantic mismatch for {unit}: {description}")
        print(f"{description} — {summary[0]}", flush=True)


if __name__ == "__main__":
    main()
