#!/usr/bin/env python3
"""Compile independent hand mutants and require each to differ from the original."""
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
MUTANTS = [
    ("month-parts", "blocks", "MONTH(12)", "MONTH(11)"),
    ("quarter-parts", "blocks", "QUARTER(4)", "QUARTER(3)"),
    ("year-parts", "blocks", "YEAR(1)", "YEAR(2)"),
    ("days-of-year", "blocks", "allocation.period.parts / 365", "allocation.period.parts / 366"),
    ("prorate-flag-ignored", "blocks", "allocation.prorate && allocation.period.parts > 0", "allocation.period.parts > 0"),
    ("prorate-day-period", "blocks", "allocation.prorate && allocation.period.parts > 0", "allocation.prorate"),
    ("open-tier-limit", "blocks", "t.open ? allocation.remaining : min", "false ? allocation.remaining : min"),
    ("no-floor-at-zero", "blocks", "max(0, limit - position)", "(limit - position)"),
    ("zero-charges-kept", "blocks", "if (charged != 0)", "if (charged >= 0)"),
    ("position-not-advanced", "blocks", "position += charged;", "position += 0;"),
    ("position-from-zero", "blocks", "decimal(38,20,HALF_EVEN) position = allocation.used;", "decimal(38,20,HALF_EVEN) position = 0;"),
    ("remaining-not-reduced", "blocks", "allocation.remaining -= charged;", "allocation.remaining -= charged / 2;"),
    ("tier-index", "blocks", "{tier: index,", "{tier: index + 1,"),
    ("tier-rate", "blocks", "rate: t.rate}", "rate: 0}"),
    ("negative-used-allowed", "blocks", "allocation.quantity >= 0 && allocation.used >= 0", "allocation.quantity >= 0"),
    ("negative-quantity-allowed", "blocks", "allocation.quantity >= 0 && allocation.used >= 0", "allocation.used >= 0"),
    ("empty-tiers-allowed", "blocks", "allocation.tiers.length > 0", "allocation.tiers.length >= 0"),
    ("open-ended-not-required", "blocks", "allocation.remaining <= 0, Rej.TIERS", "allocation.remaining <= 1000000, Rej.TIERS"),
    ("open-ended-strict", "blocks", "allocation.remaining <= 0, Rej.TIERS", "allocation.remaining < 0, Rej.TIERS"),
    ("key-day-ordinal", "key", "(blockKey.day - Date(1, 1, 1)) / 1 day + 1;", "(blockKey.day - Date(1, 1, 1)) / 1 day;"),
    ("key-month", "key", "blockKey.parts += blockKey.day.month;", "blockKey.parts += blockKey.day.day;"),
    ("key-quarter", "key", "(blockKey.day.month - 1) / 3", "blockKey.day.month / 3"),
    ("key-year", "key", "} else if (blockKey.period == BlockPeriod.YEAR) {\n        blockKey.parts += blockKey.day.year;",
     "} else if (blockKey.period == BlockPeriod.YEAR) {\n        blockKey.parts += blockKey.day.month;"),
    ("key-billing", "key", "(blockKey.billingStart - Date(1, 1, 1)) / 1 day + 1;", "(blockKey.day - Date(1, 1, 1)) / 1 day + 1;"),
    ("season-start-strict", "select", "(s.first <= md && md < s.last)", "(s.first < md && md < s.last)"),
    ("season-end-inclusive", "select", "(s.first <= md && md < s.last)", "(s.first <= md && md <= s.last)"),
    ("season-wrap-and", "select", "(md >= s.first || md < s.last)", "(md >= s.first && md < s.last)"),
    ("season-last-wins", "select", "lookup.season == null && inside", "inside"),
    ("saturday-day", "select", "const int SATURDAY = 6;", "const int SATURDAY = 7;"),
    ("holiday-any-treatment", "select", "lookup.treatment == Treatment.AS_WEEKEND && lookup.holidays[day == lookup.day]",
     "lookup.treatment != Treatment.NONE && lookup.holidays[day == lookup.day]"),
    ("yesterday-holiday", "select", "lookup.holidays[day == before].exists ? SATURDAY", "lookup.holidays[day == lookup.day].exists ? SATURDAY"),
    ("yesterday-treatment", "select", "lookup.treatment == Treatment.AS_WEEKEND && lookup.holidays[day == before]",
     "lookup.treatment == Treatment.NONE && lookup.holidays[day == before]"),
    ("window-all-day", "select", "w.start == w.end ? today in w.days", "w.start == w.end ? false"),
    ("window-end-inclusive", "select", "lookup.secs < w.end && today in w.days)\n", "lookup.secs <= w.end && today in w.days)\n"),
    ("window-start-strict", "select", "(w.start <= lookup.secs && lookup.secs", "(w.start < lookup.secs && lookup.secs"),
    ("window-weekday", "select", "lookup.secs < w.end && today in w.days)\n", "lookup.secs < w.end && yesterday in w.days)\n"),
    ("midnight-start", "select", "(lookup.secs >= w.start && today in w.days)", "(lookup.secs > w.start && today in w.days)"),
    ("midnight-start-day", "select", "(lookup.secs >= w.start && today in w.days)", "(lookup.secs >= w.start && yesterday in w.days)"),
    ("midnight-tail-day", "select", "(lookup.secs < w.end && yesterday in w.days)", "(lookup.secs < w.end && today in w.days)"),
    ("midnight-tail-strict", "select", "(lookup.secs < w.end && yesterday in w.days)", "(lookup.secs <= w.end && yesterday in w.days)"),
    ("stack-ignored", "select", "!c.stack && ", ""),
    ("register-ignored", "select", "c.register == lookup.register && ", ""),
    ("direction-ignored", "select", "&& c.direction == lookup.direction", ""),
    ("kind-ignored", "select", "c.kind == Kind.USAGE && ", ""),
    ("season-mismatch-allowed", "select", "(c.season == null || c.season == lookup.season)", "(c.season == null || lookup.season == null || c.season == lookup.season)"),
    ("season-required", "select", "(c.season == null || c.season == lookup.season)", "c.season == lookup.season"),
    ("score-order", "select", "(c.timed ? 2 : 0) + (c.season != null ? 1 : 0)", "(c.timed ? 1 : 0) + (c.season != null ? 2 : 0)"),
    ("score-tie-last", "select", "lookup.hit && score > best", "lookup.hit && score >= best"),
    ("schedule-not-checked", "select", "if (c.timed) {\n                inSchedule(lookup, c);", "if (false) {\n                inSchedule(lookup, c);"),
    ("blocks-first", "select", "lookup.priced = component.blocked || (", "lookup.priced = (component.blocked && false) || ("),
    ("block-rate", "select", "component.blocked ? component.blockRate", "component.blocked ? component.rate"),
    ("source-unresolved-priced", "select", "component.entity != null ? quote != null : component.priced", "component.entity != null ? true : component.priced"),
    ("source-multiplier", "select", "(quote.value * component.multiplier + component.adder)", "(quote.value + component.multiplier + component.adder)"),
    ("source-adder-scaled", "select", "(quote.value * component.multiplier + component.adder) * component.unitScale",
     "(quote.value * component.multiplier) * component.unitScale + component.adder"),
    ("source-unit-scale", "select", "component.adder) * component.unitScale", "component.adder)"),
    ("plain-rate-priced", "select", ": component.priced);", ": true);"),
]


def main():
    source = ROOT / "spp"
    original = (source / "tariff.spp").read_text()
    for name, unit, before, after in MUTANTS:
        if sys.argv[1:] and name not in sys.argv[1:]:
            continue
        if original.count(before) != 1:
            raise RuntimeError(f"{name}: mutation point is missing or ambiguous")
        scratch = ROOT / ".scratch" / "mutants" / name
        candidate = scratch / "source"
        candidate.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / "tariff.app", candidate / "tariff.app")
        (candidate / "tariff.spp").write_text(original.replace(before, after))
        build = scratch / "build"
        subprocess.run([ROOT / "tools/build-spp.sh", candidate, build], cwd=ROOT, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        outcome = subprocess.run([ROOT / "tools/difftest.py", unit, "--build", build],
                                 cwd=ROOT, capture_output=True, text=True)
        if outcome.returncode == 2 and ("did not terminate" in outcome.stdout or "S++ crashed" in outcome.stdout):
            print(f"{name}: caught ({'does not terminate' if 'terminate' in outcome.stdout else 'crashes'})", flush=True)
            continue
        summary = re.search(r"\b([1-9]\d*) differences", outcome.stdout)
        if outcome.returncode != 1 or summary is None:
            print(f"{name}: SURVIVED", flush=True)
            continue
        print(f"{name}: caught ({summary.group(1)} field differences)", flush=True)
    print(f"{len(MUTANTS)} mutants checked")


if __name__ == "__main__":
    main()
