#!/usr/bin/env python3
"""Compile independent hand mutants and require each to differ from the original."""
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
MUTANTS = [
    ("range-wrap-and", "schedule", "(schedule.first <= m || m <= schedule.last)", "(schedule.first <= m && m <= schedule.last)"),
    ("range-same-year", "schedule", "schedule.last < m ? 1 : 0", "schedule.last < m ? 0 : 0"),
    ("range-start-day", "schedule", "Date(year, schedule.first, 1);", "Date(year, schedule.first, 2);"),
    ("week-thursday", "schedule", "(4 - schedule.trial.dayOfWeek)", "(3 - schedule.trial.dayOfWeek)"),
    ("week-zero-based", "schedule", "/ WEEK + 1;", "/ WEEK;"),
    ("weekly-strict-day", "schedule", "day.iso >= weekday", "day.iso > weekday"),
    ("weekly-offset-sign", "schedule", "hit.day.iso - weekday : -1", "weekday - hit.day.iso : -1"),
    ("weekly-ahead-lead", "schedule", "int ahead = WEEK - weekday + lead.day.iso;", "int ahead = WEEK - weekday;"),
    ("weekly-ahead-step", "schedule", "ahead += WEEK;", "ahead += 1;"),
    ("weekly-this-week-inverted", "schedule", "int offset = schedule.due && hit", "int offset = !schedule.due && hit"),
    ("even-first-week", "schedule", "EVEN_WEEKS(2, 2)", "EVEN_WEEKS(2, 1)"),
    ("odd-first-week", "schedule", "ODD_WEEKS(2, 1)", "ODD_WEEKS(2, 2)"),
    ("daily-rest", "schedule", "rest == 0 ? 0 : schedule.period - rest", "rest == 0 ? 0 : rest"),
    ("daily-needs-period", "schedule", "schedule.firstDate == null || schedule.period <= 0", "schedule.firstDate == null"),
    ("monthly-shift-zero", "schedule", "(schedule.forceWeek || shift >= 0) ? shift : shift + WEEK;\n            Date found", "(schedule.forceWeek || shift > 0) ? shift : shift + WEEK;\n            Date found"),
    ("monthly-order-offset", "schedule", "(skip + (n - 1) * WEEK) days;", "(skip + n * WEEK) days;"),
    ("monthly-strict-future", "schedule", "found >= schedule.trial", "found > schedule.trial"),
    ("monthly-next-month", "schedule", "firstOfMonth + 1 month;", "firstOfMonth + 2 months;"),
    ("monthly-fallback-order", "schedule", "(head - 1) * WEEK", "head * WEEK"),
    ("monthly-fallback-weeks", "schedule", "(schedule.forceWeek || shift >= 0) ? shift : shift + WEEK;\n        schedule.candidate = nextMonth", "(shift >= 0) ? shift : shift + WEEK;\n        schedule.candidate = nextMonth"),
    ("monthly-period-one", "schedule", "schedule.period > 1", "schedule.period > 2"),
    ("monthly-period-base", "schedule", "(schedule.candidate.month - schedule.first)", "(schedule.candidate.month - 1)"),
    ("annual-past-day", "schedule", "thisYear < schedule.cursor", "thisYear <= schedule.cursor"),
    ("annual-leap-year", "schedule", "!isDate(1900,", "!isDate(1904,"),
    ("range-first-default", "schedule", "schedule.firstMonth == null ? 1 :", "schedule.firstMonth == null ? 2 :"),
    ("window-end-inclusive", "schedule", "schedule.candidate > schedule.to", "schedule.candidate >= schedule.to"),
    ("resume-after-day", "schedule", "schedule.cursor = schedule.candidate + 1 day;", "schedule.cursor = schedule.candidate + 2 days;"),
    ("expiry-inclusive", "next", "upcoming.nowSec > expiry", "upcoming.nowSec >= expiry"),
    ("expiry-default", "next", "? 86399 :", "? 86398 :"),
    ("collected-today", "next", "upcoming.lastDate == upcoming.today", "upcoming.lastDate != upcoming.today"),
    ("collected-time", "next", "upcoming.nowSec >= upcoming.lastSec", "upcoming.nowSec > upcoming.lastSec"),
    ("skip-today", "next", "day >= from", "day > from"),
    ("late-next-day", "next", "late ? upcoming.today + 1 day", "late ? upcoming.today"),
    ("weekly-period", "schedule", "WEEKLY(1, 1)", "WEEKLY(2, 1)"),
    ("weekly-due-ahead", "schedule", "offset = schedule.due ? ahead : -1;", "offset = schedule.due ? ahead + 1 : -1;"),
    ("annual-next-year", "schedule", "thisYear + 1 year", "thisYear + 2 years"),
    ("first-match", "next", "[day >= from].first", "[day >= from].last"),
]


def main():
    source = ROOT / "spp"
    original = (source / "collection.spp").read_text()
    for name, unit, before, after in MUTANTS:
        if sys.argv[1:] and name not in sys.argv[1:]:
            continue
        if original.count(before) != 1:
            raise RuntimeError(f"{name}: mutation point is missing or ambiguous")
        scratch = ROOT / ".scratch" / "mutants" / name
        candidate = scratch / "source"
        candidate.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / "collection.app", candidate / "collection.app")
        (candidate / "collection.spp").write_text(original.replace(before, after))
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
            print(outcome.stdout, outcome.stderr[-500:], file=sys.stderr)
            raise RuntimeError(f"{name}: expected field differences from a compiled mutant")
        print(f"{name}: caught ({summary.group(1)} field differences)", flush=True)
    print(f"{len(MUTANTS)} mutants, all caught")


if __name__ == "__main__":
    main()
