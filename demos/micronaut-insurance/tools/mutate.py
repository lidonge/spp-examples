#!/usr/bin/env python3
"""Compile independent hand mutants of insurance.spp and require each to differ from the original classes."""
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
# (name, before, after, occurrence) : occurrence 0 replaces every match, n replaces only the n-th
MUTANTS = [
    ("tri-c1-destination", "(quote.destination == Destination.EUR ? 26 : 34)", "(quote.destination == Destination.EUR ? 34 : 26)", 0),
    ("tri-c2-adults-only", "c.price = people * 26;", "c.price = quote.adults * 26;", 0),
    ("tri-c3-rate", "people * 10", "people * 11", 0),
    ("hsi-c1-apt-rate", "quote.area * 1.25", "quote.area * 1.20", 0),
    ("hsi-c1-house-rate", "quote.area * 1.50", "quote.area * 1.55", 0),
    ("hsi-c2-apt-rate", "quote.area * 0.25", "quote.area * 0.20", 0),
    ("hsi-c2-house-rate", "quote.area * 0.45", "quote.area * 0.40", 0),
    ("hsi-c3-flat", 'else if (c.code == "C3") { c.price = 30; }', 'else if (c.code == "C3") { c.price = 31; }', 1),
    ("hsi-c4-flat", "c.price = 50;", "c.price = 51;", 0),
    ("fai-c1-flat", "c.price = 10;", "c.price = 11;", 0),
    ("fai-c3-flat", 'else if (c.code == "C3") { c.price = 30; }', 'else if (c.code == "C3") { c.price = 31; }', 2),
    ("fai-c4-flat", "c.price = 40;", "c.price = 41;", 0),
    ("car-c1-flat", "c.price = 100;", "c.price = 101;", 0),
    ("markup-world", "quote.destination == Destination.WORLD", "quote.destination == Destination.EUR", 0),
    ("markup-flood-farm", "quote.product in {Product.HSI, Product.FAI} && quote.flood", "quote.product in {Product.HSI} && quote.flood", 0),
    ("markup-house-claims", "quote.claims > 1) { quote.markups += 1.25;", "quote.claims >= 1) { quote.markups += 1.25;", 0),
    ("markup-farm-claims", "quote.claims > 2) { quote.markups += 2.00;", "quote.claims >= 2) { quote.markups += 2.00;", 0),
    ("markup-car-claims", "quote.claims > 2) { quote.markups += 50.00;", "quote.claims > 3) { quote.markups += 50.00;", 0),
    ("markup-rounding", "(c.price * factor).roundHalfUp(2)", "(c.price * factor).roundDown(2)", 0),
    ("total-largest-cover", "quote.total = quote.covers.price.sum;", "quote.total = quote.covers.price.max;", 0),
    ("markup-unpriced-covers", "quote.covers[priced]) { c.price", "quote.covers) { c.price", 0),
    ("term-bounds-exclusive", "termination.at in [last.coverFrom, last.coverTo]", "termination.at > last.coverFrom && termination.at < last.coverTo", 0),
    ("term-oldest-version", "termination.versions.number.max", "termination.versions.number.min", 0),
    ("term-days-exclusive", "(termination.at - last.coverFrom) / 1 day + 1)", "(termination.at - last.coverFrom) / 1 day)", 0),
    ("term-denominator", "((last.coverTo - last.coverFrom) / 1 day + 1);", "((last.coverTo - last.coverFrom) / 1 day);", 0),
    ("term-factor-scale", "decimal(24,20,HALF_UP) factor", "decimal(24,3,HALF_UP) factor", 0),
    ("term-price-rounding", "(line.price * factor).roundHalfUp(2)", "(line.price * factor).roundDown(2)", 0),
    ("term-valid-from", "next.validFrom = termination.at + 1 day;", "next.validFrom = termination.at;", 0),
    ("term-number", "next.number += 1;", "next.number += 2;", 0),
    ("term-total", "next.total = next.lines.price.sum;", "next.total = last.total;", 0),
    ("balance-received-before", "kind == Payment.RECEIVED && date <= at", "kind == Payment.RECEIVED && date < at", 0),
    ("balance-expected-ignored", "kind != Payment.RECEIVED && date <= at", "kind == Payment.RELEASED && date <= at", 0),
    ("offer-days", "+ 30 days <", "+ 31 days <", 0),
    ("offer-boundary", "< offerAge.at;", "<= offerAge.at;", 0),
]


def main():
    source = ROOT / "spp"
    original = (source / "insurance.spp").read_text()
    for name, before, after, nth in MUTANTS:
        if sys.argv[1:] and name not in sys.argv[1:]:
            continue
        if original.count(before) < max(1, nth):
            raise RuntimeError(f"{name}: mutation point is missing")
        if nth:
            parts = original.split(before)
            mutated = before.join(parts[:nth]) + after + before.join(parts[nth:])
        else:
            mutated = original.replace(before, after)
        scratch = ROOT / ".scratch" / "mutants" / name
        candidate = scratch / "source"
        candidate.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / "insurance.app", candidate / "insurance.app")
        (candidate / "insurance.spp").write_text(mutated)
        build = scratch / "build"
        subprocess.run([ROOT / "tools/build-spp.sh", candidate, build], cwd=ROOT, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        outcome = subprocess.run([ROOT / "tools/difftest.py", "--build", build, "--count", "300"],
                                 cwd=ROOT, capture_output=True, text=True)
        if outcome.returncode == 2 and "S++ crashed" in outcome.stdout:
            print(f"{name}: caught (S++ crashes)", flush=True)
            continue
        total = sum(int(n) for n in re.findall(r"\b(\d+) differences", outcome.stdout))
        if total == 0:
            print(outcome.stdout, outcome.stderr[-500:], file=sys.stderr)
            raise RuntimeError(f"{name}: mutant was not caught")
        print(f"{name}: caught ({total} field differences)", flush=True)
    print(f"{len(MUTANTS)} mutants, all caught")


if __name__ == "__main__":
    main()
