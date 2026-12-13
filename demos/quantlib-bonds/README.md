# QuantLib fixed rate bond on S++

[QuantLib](https://www.quantlib.org) is the open-source library for quantitative finance (modified BSD licence). This directory holds its day count conventions, schedule generation with business day adjustment, and fixed rate bond coupons with accrued interest rewritten in S++, checked against the unmodified QuantLib 1.44 on 3 x 1,280 cases with 0 differences.

Oracle: lballabio/QuantLib v1.44, commit ab4cb476d35f7275834bc05b47d1324403d1823b, modified BSD licence (`oracle/UPSTREAM-LICENSE`).
Capital markets, fixed income: year fractions, coupon schedules, coupon amounts and accrued interest.

The oracle runs the QuantLib 1.44 Python package (`oracle/original.py`, `ORACLE_PYTHON` names an interpreter that has it). QuantLib calendars share one implementation object, so the driver resets added holidays after every case.

| Unit | Upstream | S++ scenario | Cases |
|---|---|---|---:|
| Day count | `DayCounter.yearFraction` (11 counters) | `yearFraction` | 1,280 (2,560 fields) |
| Schedule | `Schedule` (3 rules, 5 conventions, end of month, first and next to last) | `makeSchedule` | 1,280 (359 rejected, 14,154 fields) |
| Fixed rate bond | `FixedRateBond`, accrued amount | `priceBond` | 1,280 (309 rejected, 69,770 fields) |

`tools/difftest.py` prints cases, rejected cases, compared fields and differences per unit (0 differences in every unit). Year fractions are compared to 1e-12 and amounts to 1e-9 (decimal against binary floating point), dates and rejections exactly (see `specs/qlbond.md`).
Fixtures include month ends and 29 February (as start, end and in between), whole years apart, terminations on exact multiples of the tenor, a first or next to last date on the effective or termination date, dates that collapse after adjustment, weekend-only and holiday calendars, a zero tenor, and the QuantLib rejections.

Mutation check: 53 hand mutants of the S++ (every counter's day rules, leap day handling, convention rules, month end rule, rule loops, first and next to last date, degenerate checks, coupon and accrued arithmetic) are compiled one by one and must differ from the original (`tools/mutate.py`, result in `evidence/mutants.log`). Six more candidates were removed as equivalent (two loop bounds whose last date is added by the following step in either case, a month end flag that is already neutral for two-date schedules, a date order check that the schedule check repeats, a lower bound on the first date that the normalisation of `first == effective` makes unreachable, and accrual from the coupon start day, which adds a zero fraction).

## Lines of code (tools/loc.py, same rule both sides, code lines only)

Upstream logic of the translated functions 295 lines (day counters 109, calendar adjustment 67, schedule 94, coupon, accrual and interest rate 25; details in `evidence/loc.log`); S++ 186 logic lines plus 14 declaration lines.

## Run

    export BASIC_CLI_JAR=<fresh Basic CLI> SDK_M2=<Maven cache> ORACLE_PYTHON=<python with QuantLib 1.44>   # JDK 25
    tools/fetch-upstream.sh && tools/build-spp.sh && for u in daycount schedule bond; do tools/difftest.py $u; done && tools/mutate.py
    python3 tools/loc.py .scratch/upstream < tools/loc-slice.txt; python3 tools/loc.py --spp spp/qlbond.spp

Checked with the S++ Basic command line built from spp-basic main at commit 5e34bb28 (2026-12-12).
