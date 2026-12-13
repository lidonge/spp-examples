#!/usr/bin/env python3
"""Compile independent hand mutants and require each to differ from the original."""
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
MUTANTS = [
    ("orient-w-5", "r in {0, 5} ? parcel.width", "r in {0, 4} ? parcel.width"),
    ("orient-w-h", "r in {1, 2} ? parcel.height : parcel.depth;\n    parcel.dh", "r in {1, 3} ? parcel.height : parcel.depth;\n    parcel.dh"),
    ("orient-h-3", "r in {0, 3} ? parcel.height", "r in {0, 2} ? parcel.height"),
    ("orient-h-w", "r in {1, 4} ? parcel.width", "r in {1, 5} ? parcel.width"),
    ("orient-d-1", "r in {0, 1} ? parcel.depth", "r in {0, 2} ? parcel.depth"),
    ("orient-d-w", "r in {2, 3} ? parcel.width", "r in {2, 4} ? parcel.width"),
    ("overlap-x-touch", ".abs < placed.dw + parcel.dw", ".abs <= placed.dw + parcel.dw"),
    ("overlap-y-touch", ".abs < placed.dh + parcel.dh", ".abs <= placed.dh + parcel.dh"),
    ("overlap-z-touch", ".abs < placed.dd + parcel.dd", ".abs <= placed.dd + parcel.dd"),
    ("overlap-y-sign", "placed.dh - parcel.dh).abs", "placed.dh + parcel.dh).abs"),
    ("overlap-z-axis", "(2 * (placed.z - parcel.z)", "(2 * (placed.y - parcel.y)"),
    ("overlap-or", "parcel.dh\n        && (2 * (placed.z", "parcel.dh\n        || (2 * (placed.z"),
    ("inside-width-touch", "pack.pivot.x + parcel.dw <= crate.width", "pack.pivot.x + parcel.dw < crate.width"),
    ("inside-height-touch", "pack.pivot.y + parcel.dh <= crate.height", "pack.pivot.y + parcel.dh < crate.height"),
    ("inside-depth-touch", "pack.pivot.z + parcel.dd <= crate.depth", "pack.pivot.z + parcel.dd < crate.depth"),
    ("inside-last-rotation", "        if (!inside) {\n            parcel.rotation = r;", "        if (true) {\n            parcel.rotation = r;"),
    ("weight-touch", "crate.load + parcel.weight <= crate.maxWeight", "crate.load + parcel.weight < crate.maxWeight"),
    ("weight-load", "crate.load += parcel.weight;", "crate.load += 1;"),
    ("restore-on-weight", "if (!inside || clash) {", "if (!inside || clash || !pack.fit) {"),
    ("restore-outside-only", "if (!inside || clash) {", "if (!inside) {"),
    ("restore-clash-only", "if (!inside || clash) {", "if (clash) {"),
    ("clash-last-only", "clash = clash || pack.hit;", "clash = pack.hit;"),
    ("empty-corner", "pack.pivot.x = 0;", "pack.pivot.x = 1;"),
    ("empty-crate-test", "crate.placed.length == 0", "crate.placed.length == 1"),
    ("pivot-width", "(axis == 0 ? base.dw : 0)", "(axis == 1 ? base.dw : 0)"),
    ("pivot-height", "(axis == 1 ? base.dh : 0)", "(axis == 2 ? base.dh : 0)"),
    ("pivot-depth", "(axis == 2 ? base.dd : 0)", "(axis == 0 ? base.dd : 0)"),
    ("pivot-first-hit", "done = pack.fit;", "done = true;"),
    ("round-width", "p.width = p.width.roundHalfEven", "p.width = p.width.roundHalfUp"),
    ("round-weight", "p.weight = p.weight.roundHalfEven", "p.weight = p.weight.roundDown"),
    ("round-volume", "p.volume = (p.width * p.height * p.depth).roundHalfEven", "p.volume = (p.width * p.height * p.depth).roundDown"),
    ("round-crate-volume", "c.volume = (c.width * c.height * c.depth).roundHalfEven", "c.volume = (c.width * c.height * c.depth).roundHalfUp"),
    ("round-max-weight", "c.maxWeight = c.maxWeight.roundHalfEven", "c.maxWeight = c.maxWeight.roundHalfUp"),
    ("sort-parcel-direction", "pack.biggerFirst ? pack.parcels[volume > p.volume].length : pack.parcels[volume < p.volume].length",
     "pack.biggerFirst ? pack.parcels[volume < p.volume].length : pack.parcels[volume > p.volume].length"),
    ("sort-parcel-ties", "pack.parcels[volume == p.volume && no < p.no]", "pack.parcels[volume == p.volume && no > p.no]"),
    ("sort-crate-direction", "pack.biggerFirst ? pack.crates[volume > c.volume].length : pack.crates[volume < c.volume].length",
     "pack.biggerFirst ? pack.crates[volume < c.volume].length : pack.crates[volume > c.volume].length"),
    ("sort-crate-ties", "pack.crates[volume == c.volume && no < c.no]", "pack.crates[volume == c.volume && no > c.no]"),
    ("distribute-inverted", "if (pack.distribute) {", "if (!pack.distribute) {"),
    ("distribute-ignored", "if (!p.gone) {", "if (true) {"),
    ("unfit-nonempty", "        if (!done) {\n            crate.unfit += parcel;", "        if (false) {\n            crate.unfit += parcel;"),
    ("unfit-empty", "if (!pack.fit) {\n            crate.unfit += parcel;", "if (false) {\n            crate.unfit += parcel;"),
]


def main():
    source = ROOT / "spp"
    original = (source / "packing.spp").read_text()
    for name, before, after in MUTANTS:
        if sys.argv[1:] and name not in sys.argv[1:]:
            continue
        if original.count(before) != 1:
            raise RuntimeError(f"{name}: mutation point is missing or ambiguous")
        scratch = ROOT / ".scratch" / "mutants" / name
        candidate = scratch / "source"
        candidate.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / "packing.app", candidate / "packing.app")
        (candidate / "packing.spp").write_text(original.replace(before, after))
        build = scratch / "build"
        subprocess.run([ROOT / "tools/build-spp.sh", candidate, build], cwd=ROOT, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        outcome = subprocess.run([ROOT / "tools/difftest.py", "--build", build], cwd=ROOT, capture_output=True, text=True)
        if outcome.returncode == 2 and ("did not terminate" in outcome.stdout or "S++ crashed" in outcome.stdout):
            print(f"{name}: caught ({'does not terminate' if 'terminate' in outcome.stdout else 'crashes'})", flush=True)
            continue
        summary = re.search(r"\b([1-9]\d*) differences", outcome.stdout)
        if outcome.returncode != 1 or summary is None:
            print(outcome.stdout, outcome.stderr[-500:], file=sys.stderr)
            print(f"{name}: SURVIVED", flush=True)
            continue
        print(f"{name}: caught ({summary.group(1)} field differences)", flush=True)
    print(f"{len(MUTANTS)} mutants checked")


if __name__ == "__main__":
    main()
