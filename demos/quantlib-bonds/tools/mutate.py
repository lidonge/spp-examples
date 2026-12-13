#!/usr/bin/env python3
"""Compile independent hand mutants and require each to differ from the original."""
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
MUTANTS = [
    ("act360-denominator", "daycount", "deal.fraction = deal.days / 360;\n    } else if (deal.counter == Counter.ACT365F)", "deal.fraction = deal.days / 365;\n    } else if (deal.counter == Counter.ACT365F)"),
    ("act365-denominator", "daycount", "deal.fraction = deal.days / 365;\n    } else if (deal.counter == Counter.ACT_ISDA)", "deal.fraction = deal.days / 360;\n    } else if (deal.counter == Counter.ACT_ISDA)"),
    ("usa-both-february-ends", "daycount", "if (feb1) { if (feb2) { d2 = 30; } d1 = 30; }", "if (feb1) { d1 = 30; }"),
    ("usa-31-needs-30", "daycount", "if (d2 == 31 && d1 >= 30) { d2 = 30; }\n        if (d1 == 31) { d1 = 30; }\n    } else if (c == Counter.T_BOND)",
     "if (d2 == 31) { d2 = 30; }\n        if (d1 == 31) { d1 = 30; }\n    } else if (c == Counter.T_BOND)"),
    ("bond-basis-31", "daycount", "if (d2 == 31 && d1 == 30) { d2 = 30; }", "if (d2 == 31) { d2 = 30; }"),
    ("nasd-month-roll", "daycount", "if (d2 == 31 && d1 < 30) { d2 = 1; m2 += 1; }", "if (d2 == 31 && d1 < 30) { d2 = 30; }"),
    ("nasd-end-needs-30", "daycount", "if (d2 == 31 && d1 >= 30) { d2 = 30; }\n        if (d2 == 31 && d1 < 30)", "if (d2 == 31) { d2 = 30; }\n        if (d2 == 31 && d1 < 30)"),
    ("italian-start-february", "daycount", "if (deal.fromDay.month == 2 && d1 > 27) { d1 = 30; }", "if (deal.fromDay.month == 2 && d1 > 28) { d1 = 30; }"),
    ("italian-end-february", "daycount", "if (m2 == 2 && d2 > 27) { d2 = 30; }", "if (m2 == 2 && d2 > 28) { d2 = 30; }"),
    ("isda-start-february", "daycount", "            if (feb1) { d1 = 30; }\n            if (deal.toDay", "            if (deal.toDay"),
    ("isda-termination-exempt", "daycount", "deal.toDay != deal.termination && feb2", "feb2"),
    ("euro-end-31", "daycount", "        if (d2 == 31) { d2 = 30; }\n        if (c == Counter.T_ITALIAN)", "        if (c == Counter.T_ITALIAN)"),
    ("month-weight", "daycount", "30 * (m2 - deal.fromDay.month)", "31 * (m2 - deal.fromDay.month)"),
    ("isda-whole-years", "daycount", "sum = b.year - a.year - 1;", "sum = b.year - a.year;"),
    ("isda-start-year-length", "daycount", "(a.isLeapYear ? 366 : 365);\n        sum += ((b", "365;\n        sum += ((b"),
    ("isda-end-year-length", "daycount", "(b.isLeapYear ? 366 : 365)", "(a.isLeapYear ? 366 : 365)"),
    ("isda-sign", "daycount", "deal.fraction = deal.fromDay > deal.toDay ? -sum : sum;", "deal.fraction = sum;"),
    ("afb-leap-day-bump", "daycount", "        if (temp.day == 28 && temp.month == 2 && temp.isLeapYear) { temp = temp + 1 day; }\n", ""),
    ("afb-year-step-strict", "daycount", "if (temp >= a) { whole += 1; end = temp; }", "if (temp > a) { whole += 1; end = temp; }"),
    ("afb-leap-end-inclusive", "daycount", "end > Date(end.year, 2, 29) && a <= Date(end.year, 2, 29)", "end >= Date(end.year, 2, 29) && a <= Date(end.year, 2, 29)"),
    ("afb-leap-start-strict", "daycount", "end > Date(a.year, 2, 29) && a <= Date(a.year, 2, 29)", "end > Date(a.year, 2, 29) && a < Date(a.year, 2, 29)"),
    ("afb-sign", "daycount", "deal.fraction = a == deal.toDay && a != deal.fromDay ? -sum : sum;", "deal.fraction = sum;"),
    ("follow-direction", "schedule", "deal.rolling == Convention.FOLLOWING || deal.rolling == Convention.MODIFIED_FOLLOWING ? 1 : -1;", "deal.rolling == Convention.FOLLOWING ? 1 : -1;"),
    ("sunday-open", "schedule", "while ((deal.weekends && r.dayOfWeek >= 6) || deal.holidays[day == r].exists) { r = r + step days; }",
     "while ((deal.weekends && r.dayOfWeek >= 7) || deal.holidays[day == r].exists) { r = r + step days; }"),
    ("holidays-ignored", "schedule", "(deal.weekends && r.dayOfWeek >= 6) || deal.holidays[day == r].exists) { r = r + step days; }",
     "(deal.weekends && r.dayOfWeek >= 6)) { r = r + step days; }"),
    ("modified-year-test", "schedule", "&& r.month != deal.moving.month)", "&& r.year != deal.moving.year)"),
    ("modified-preceding-plain", "schedule", "(deal.rolling == Convention.MODIFIED_FOLLOWING || deal.rolling == Convention.MODIFIED_PRECEDING)\n                &&",
     "(deal.rolling == Convention.MODIFIED_FOLLOWING)\n                &&"),
    ("modified-fallback-same-way", "schedule", "while ((deal.weekends && r.dayOfWeek >= 6) || deal.holidays[day == r].exists) { r = r - step days; }",
     "while ((deal.weekends && r.dayOfWeek >= 6) || deal.holidays[day == r].exists) { r = r + step days; }"),
    ("differs-always", "schedule", "deal.differ = other != deal.moved;", "deal.differ = true;"),
    ("zero-end-of-month-allowed", "schedule", "require(!(deal.rule == Rule.ZERO && deal.months > 0 && deal.endOfMonth), Rej.NULL_SEED);", "require(true, Rej.NULL_SEED);"),
    ("next-to-last-lower-bound", "schedule", "deal.nextToLast >= deal.effective && deal.nextToLast < deal.termination", "deal.nextToLast > deal.effective && deal.nextToLast < deal.termination"),
    ("backward-no-month-end", "schedule", "boolean monthEnd = deal.endOfMonth && (seed + 1 day).month != seed.month;\n    deal.reverse", "boolean monthEnd = false;\n    deal.reverse"),
    ("forward-first-seed", "schedule", "Date seed = firstD != null ? firstD : deal.effective;", "Date seed = deal.effective;"),
    ("backward-next-to-last-dropped", "schedule", "if (seed != deal.termination) { deal.reverse += {day: seed}; }", ""),
    ("backward-tenor-step", "schedule", "shift += deal.months;\n        temp = monthEnd ? (seed - shift months)", "shift += 1;\n        temp = monthEnd ? (seed - shift months)"),
    ("forward-tenor-step", "schedule", "shift += deal.months;\n        temp = monthEnd ? (seed + shift months)", "shift += 1;\n        temp = monthEnd ? (seed + shift months)"),
    ("forward-stub-convention", "schedule", "deal.rolling = deal.terminationConvention;\n    deal.left = back;", "deal.rolling = deal.convention;\n    deal.left = back;"),
    ("zero-rule-only", "schedule", "if (deal.months == 0 || deal.rule == Rule.ZERO) {\n        deal.raw", "if (deal.rule == Rule.ZERO) {\n        deal.raw"),
    ("end-of-month-seed-rolls", "schedule", "deal.moving = seed + 1 day; deal.rolling = Convention.FOLLOWING;", "deal.moving = seed + 1 day; deal.rolling = Convention.PRECEDING;"),
    ("end-of-month-ends", "schedule", "monthEnd && i > 0 && i < n - 1 ?", "monthEnd && i < n - 1 ?"),
    ("termination-convention", "schedule", "deal.rolling = i == n - 1 ? deal.terminationConvention : deal.convention;", "deal.rolling = deal.convention;"),
    ("drop-next-to-last-strict", "schedule", "deal.adjusted[n - 2].day >= deal.adjusted[n - 1].day", "deal.adjusted[n - 2].day > deal.adjusted[n - 1].day"),
    ("drop-second-strict", "schedule", "deal.kept[1].day <= deal.kept[0].day", "deal.kept[1].day < deal.kept[0].day"),
    ("single-date-schedule", "schedule", "require(deal.dates.length > 1, Rej.DEGENERATE);", "require(deal.dates.length > 0, Rej.DEGENERATE);"),
    ("payment-convention", "bond", "deal.rolling = deal.paymentConvention; adjust(deal);", "deal.rolling = deal.convention; adjust(deal);"),
    ("coupon-face", "bond", "amount: 100 * deal.rate * deal.fraction}", "amount: 99 * deal.rate * deal.fraction}"),
    ("coupon-accrual-start", "bond", "deal.fromDay = deal.dates[i - 1].day; deal.toDay = deal.dates[i].day;\n        deal.decreasing", "deal.fromDay = deal.dates[0].day; deal.toDay = deal.dates[i].day;\n        deal.decreasing"),
    ("redemption-date", "bond", "deal.redemption = deal.moved;", "deal.redemption = deal.dates[0].day;"),
    ("accrued-settlement-day", "bond", "c.payment > deal.settlement", "c.payment >= deal.settlement"),
    ("accrued-past-end", "bond", "deal.settlement < c.end ? deal.settlement : c.end", "deal.settlement"),
    ("accrued-all-coupons", "bond", "if (due != null && c.payment == due && deal.settlement > c.start)", "if (due != null && deal.settlement > c.start)"),
    ("accrued-face", "bond", "deal.accrued += 100 * deal.rate", "deal.accrued += 101 * deal.rate"),
    ("decreasing-dates-allowed", "bond", "deal.decreasing = deal.decreasing || deal.fromDay > deal.toDay;", "deal.decreasing = false;"),
]


def main():
    source = ROOT / "spp"
    original = (source / "qlbond.spp").read_text()
    for name, unit, before, after in MUTANTS:
        if sys.argv[1:] and name not in sys.argv[1:]:
            continue
        if original.count(before) != 1:
            raise RuntimeError(f"{name}: mutation point is missing or ambiguous")
        scratch = ROOT / ".scratch" / "mutants" / name
        candidate = scratch / "source"
        candidate.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / "qlbond.app", candidate / "qlbond.app")
        (candidate / "qlbond.spp").write_text(original.replace(before, after))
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
