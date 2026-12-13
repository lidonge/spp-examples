#!/usr/bin/env python3
"""Mutation check (output: evidence/mutants.txt). Each mutant changes one expression of the S++, is generated and compiled in an isolated
directory, and is compared with the original Groovy on 400 cases of the unit it affects. A mutant is caught when at least one field differs.
Usage: tools/mutate.py [NAME...]"""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = Path(__file__).resolve().parents[1]
STOCK, AVAIL = "stock.spp", "availability.spp"
MUTANTS = [
    ("transfer-exact-stock-rejected", "transfer", STOCK, "currentUnits >= stockMove.requestedUnits", "currentUnits > stockMove.requestedUnits"),
    ("transfer-other-inventory-unchecked", "transfer", STOCK, "require(stockMove.otherHasInventory, Rejection.MISSING_INVENTORY);", "require(true, Rejection.MISSING_INVENTORY);"),
    ("issue-not-a-depot-allowed", "posting", STOCK, "require(stockMove.depot, Rejection.NOT_A_DEPOT);", "require(true, Rejection.NOT_A_DEPOT);"),
    ("receipt-inventory-unchecked", "posting", STOCK, "atomic check checkReceipt(StockMove) {\n    require(stockMove.hasInventory, Rejection.MISSING_INVENTORY);",
     "atomic check checkReceipt(StockMove) {\n    require(true, Rejection.MISSING_INVENTORY);"),
    ("adjust-raise-by-one-more", "adjustment", STOCK, "stockMove.requestedUnits - stockMove.currentUnits;", "stockMove.requestedUnits - stockMove.currentUnits + 1;"),
    ("adjust-lower-wrong-way", "adjustment", STOCK, "destination.units -> source.units : stockMove.currentUnits", "source.units -> destination.units : stockMove.currentUnits"),
    ("adjust-zero-count-rejected", "adjustment", STOCK, "requestedUnits >= 0, Rejection.INVALID_COUNT", "requestedUnits > 0, Rejection.INVALID_COUNT"),
    ("adjust-unchanged-allowed", "adjustment", STOCK, "require(stockMove.requestedUnits != stockMove.currentUnits, Rejection.UNCHANGED_COUNT);", "require(true, Rejection.UNCHANGED_COUNT);"),
    ("adjust-duplicate-time-allowed", "adjustment", STOCK, "require(!stockMove.duplicateTime, Rejection.DUPLICATE_TIME);", "require(true, Rejection.DUPLICATE_TIME);"),
    ("expiry-cutoff-day-kept", "availability", AVAIL, "/ 1 day > 0;", "/ 1 day >= 0;"),
    ("expiry-policy-ignored", "availability", AVAIL, "!av.policy.subtracts", "false"),
    ("expiry-horizon-ignored", "availability", AVAIL, "av.asOf + av.policy.daysAhead days", "av.asOf"),
    ("expired-from-on-hand", "availability", AVAIL, "av.available - av.afterExpiry", "av.onHand - av.afterExpiry"),
    ("debit-counted-as-credit", "availability", AVAIL, "e.kind == EntryKind.DEBIT ? 0 - e.quantity : e.quantity", "e.quantity"),
    ("count-ignores-lot", "availability", AVAIL, "\n            && lot == e.lot))].exists", "))].exists"),
    ("product-count-ignored", "availability", AVAIL, "&& (kind == EntryKind.PRODUCT_INVENTORY\n            || (", "&& (false\n            || ("),
    ("picks-not-subtracted", "availability", AVAIL, "slot.onHand - slot.allocated - slot.held", "slot.onHand - slot.held"),
    ("recalled-not-held", "availability", AVAIL, "slot.hold || slot.recalled ? slot.onHand : 0", "slot.hold ? slot.onHand : 0"),
    ("picks-ignore-bin", "availability", AVAIL, "av.picks[lot == slot.lot && bin == slot.bin]", "av.picks[lot == slot.lot]"),
    ("on-hand-ignores-bin", "availability", AVAIL, "av.entries[admitted && lot == slot.lot && bin == slot.bin].delta.sum", "av.entries[admitted && lot == slot.lot].delta.sum"),
    ("empty-slot-counted", "availability", AVAIL, "slot.present = av.entries[admitted && lot == slot.lot && bin == slot.bin].exists;", "slot.present = true;"),
]


def run(mutant):
    name, unit, filename, correct, wrong = mutant
    with tempfile.TemporaryDirectory(prefix=f"mutant-{name}-", dir=ROOT / ".scratch") as directory:
        build = Path(directory)
        source = build / "spp"
        source.mkdir()
        for original in sorted((ROOT / "spp").iterdir()):
            text = original.read_text()
            if original.name == filename:
                if text.count(correct) != 1:
                    return f"{name}: pattern occurs {text.count(correct)} times"
                text = text.replace(correct, wrong, 1)
            (source / original.name).write_text(text)
        env = dict(os.environ, OPENBOXES_BUILD=str(build), OPENBOXES_SPP_SOURCE=str(source))
        built = subprocess.run(["tools/build-spp.sh"], cwd=ROOT, env=env, capture_output=True, text=True)
        if built.returncode:
            return f"{name}: build failed"
        result = subprocess.run(["tools/difftest.py", unit, "--count", "400", "--logs", str(build / "logs")],
                                cwd=ROOT, env=env, text=True, capture_output=True)
        last = result.stdout.strip().splitlines()[-1] if result.stdout.strip() else "no output"
        return f"{name}: {last}" + ("" if result.returncode == 1 else "   NOT CAUGHT")


def main():
    (ROOT / ".scratch").mkdir(exist_ok=True)
    names = sys.argv[1:]
    chosen = [m for m in MUTANTS if not names or m[0] in names]
    with ThreadPoolExecutor(3) as pool:
        results = list(pool.map(run, chosen))
    print("\n".join(results))
    print(f"{sum('NOT CAUGHT' not in r and 'failed' not in r and 'occurs' not in r for r in results)} of {len(results)} mutants caught")


if __name__ == "__main__":
    main()
