#!/usr/bin/env python3
"""Compile independent hand mutants of farm.spp and require each to differ from the original Crop."""
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
MUTANTS = [
    ("rules-seeding-to-seeding", "dst.kind in {Stage.SEEDING, Stage.GROWING}", "dst.kind in {Stage.GROWING}"),
    ("rules-growing-either", "src.kind == Stage.GROWING && dst.kind == Stage.GROWING", "src.kind == Stage.GROWING"),
    ("move-same-area-allowed", "require(shift.from != shift.to, Rej.MOVE_SAME_AREA);", "require(true, Rej.MOVE_SAME_AREA);"),
    ("move-zero-quantity", "shift.quantity > 0, Rej.MOVE_INVALID_QUANTITY", "shift.quantity >= 0, Rej.MOVE_INVALID_QUANTITY"),
    ("move-whole-stock-refused", "plot.qty >= shift.quantity", "plot.qty > shift.quantity"),
    ("move-source-label", "source: shift.from, seeded", "source: shift.to, seeded"),
    ("move-seeded-total", "seeded: shift.quantity}", "seeded: 0}"),
    ("move-destination-optional", "require(dst != null, Rej.MOVE_DESTINATION_NOT_FOUND);", "require(true, Rej.MOVE_DESTINATION_NOT_FOUND);"),
    ("harvest-any-area", "src.kind == Stage.GROWING, Rej.HARVEST_INVALID_SOURCE", "src.kind != Stage.OTHER, Rej.HARVEST_INVALID_SOURCE"),
    ("harvest-empty-ok", "|| plot.qty > 0, Rej.HARVEST_NOT_ENOUGH_QUANTITY", "|| plot.qty >= 0, Rej.HARVEST_NOT_ENOUGH_QUANTITY"),
    ("harvest-partial-takes-all", "harvest.units = all ? plot.qty : 0;", "harvest.units = plot.qty;"),
    ("harvest-kilo-factor", "harvest.unit == Unit.KG ? 1000 : 1", "harvest.unit == Unit.KG ? 100 : 1"),
    ("harvest-unit-other", "harvest.unit == Unit.KG ? 1000 : 1", "harvest.unit == Unit.GR ? 1 : 1000"),
    ("harvest-initial-rule", "(all && plot.initial) || plots[initial].first.qty == 0", "(all && plot.initial) && plots[initial].first.qty == 0"),
    ("harvest-moved-rule", "(all && !plot.initial) || plots[!initial && qty != 0].empty", "plots[!initial && qty != 0].empty"),
    ("harvest-archive-either", "harvest.status = initialEmpty && movedEmpty", "harvest.status = initialEmpty || movedEmpty"),
    ("harvest-partial-mark", "plot.reaped = true;", "plot.reaped = harvest.type == HarvestType.ALL;"),
    ("dump-whole-stock-refused", "plot.qty >= dump.quantity", "plot.qty > dump.quantity"),
    ("dump-zero-quantity", "dump.quantity > 0, Rej.DUMP_INVALID_QUANTITY", "dump.quantity >= 0, Rej.DUMP_INVALID_QUANTITY"),
    ("dump-initial-emptied", "plot.initial ? left == 0 :", "plot.initial ? left == 1 :"),
    ("dump-moved-quirk", "left == 0 || plots[!initial && area != dump.area].empty", "left == 0 && plots[!initial && area != dump.area].empty"),
    ("dump-initial-moved-check", "plot.initial ? plots[!initial && qty != 0].empty", "plot.initial ? plots[!initial].empty"),
    ("dump-mark", "plot.discarded = true;", "plot.discarded = left == 0;"),
    ("sow-zero-quantity", "seeding.quantity > 0", "seeding.quantity >= 0"),
    ("sow-tray-cell", "seeding.cell > 0", "seeding.cell >= 0"),
    ("sow-crop-type", "seeding.kind != Stage.OTHER", "seeding.kind != Stage.GROWING"),
]


def main():
    source = ROOT / "spp"
    original = (source / "farm.spp").read_text()
    for name, before, after in MUTANTS:
        if sys.argv[1:] and name not in sys.argv[1:]:
            continue
        if original.count(before) < 1:
            raise RuntimeError(f"{name}: mutation point is missing")
        scratch = ROOT / ".scratch" / "mutants" / name
        candidate = scratch / "source"
        candidate.mkdir(parents=True, exist_ok=True)
        for suffix in ("app", "phy"):
            shutil.copyfile(source / f"farm.{suffix}", candidate / f"farm.{suffix}")
        (candidate / "farm.spp").write_text(original.replace(before, after, 1))
        build = scratch / "build"
        subprocess.run([ROOT / "tools/build-spp.sh", candidate, build], cwd=ROOT, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        outcome = subprocess.run([ROOT / "tools/difftest.py", "--build", build, "--count", "600"],
                                 cwd=ROOT, capture_output=True, text=True)
        if outcome.returncode == 2 and "S++ crashed" in outcome.stdout:
            print(f"{name}: caught (S++ crashes)", flush=True)
            continue
        total = sum(int(n) for n in re.findall(r"\b(\d+) differences", outcome.stdout))
        if total == 0:
            print(outcome.stdout, outcome.stderr[-500:], file=sys.stderr)
            raise RuntimeError(f"{name}: mutant was not caught")
        print(f"{name}: caught ({total} differing cases)", flush=True)
    print(f"{len(MUTANTS)} mutants, all caught")


if __name__ == "__main__":
    main()
