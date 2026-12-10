#!/bin/bash
# Grid strength check: apply one-line mutants to the accepted fragments, one at a time, and count the differing cases.
# Every mutant must be caught (differing cases > 0). Needs the same environment as tools/build-spp.sh; run tools/kb_cases.py grid first.
cd "$(dirname "$0")/.."
run() {  # NAME FRAG SED-EXPR
  cp frag/$2.spp .scratch/mutant.bak; sed -i "$3" frag/$2.spp
  if cmp -s frag/$2.spp .scratch/mutant.bak; then echo "$1: sed did not apply"; cp .scratch/mutant.bak frag/$2.spp; return 1; fi
  tools/assemble.sh && tools/build-spp.sh > /dev/null 2>&1 && r=$(python3 tools/difftest.py --cases .scratch/cases.jsonl --expected .scratch/expected.jsonl --show 0 | grep -o "differing cases [0-9]*")
  cp .scratch/mutant.bak frag/$2.spp
  echo "$1 ($2): ${r:-build failed}"
}
run "fixed-30-day proration ignores the month change" prorate "s/Proration.toDay.month != Proration.fromDay.month/false/"
run "no partial-month correction in whole periods" wholePeriods "s/months = months - 1;/months = months - 0;/"
run "first bill cycle date may equal the start" firstBillingCycleDate "s/while (Interval.firstBcd < Interval.startDay)/while (Interval.firstBcd <= Interval.startDay)/"
run "no month-end clipping of the bill cycle day" firstBillingCycleDate "s/(min(Interval.billCycleDay, Interval.firstBcd.daysInMonth) - 1)/(Interval.billCycleDay - 1)/"
run "in-arrear period ending on the target date not billed" inArrearEffectiveEnd "s/while (Interval.futureDate <= Interval.targetDay)/while (Interval.futureDate < Interval.targetDay)/"
run "greedy in-arrear always extends to the next date" inArrearEffectiveEnd "s/if (Interval.greedy \&\& Interval.effectiveEnd != Interval.targetDay)/if (Interval.greedy)/"
run "amount rounded down instead of half-up" emitItem "s/BigDecimal(15,2,HALF_UP) amount2/BigDecimal(15,2,DOWN) amount2/"
run "leading proration measured forwards from the start" prorateBeforeFirst "s/Proration.previousCycleDay = Proration.toDay - Interval.periodMonths months - Interval.periodDays days;/Proration.previousCycleDay = Proration.fromDay; Proration.nextCycleDay = Proration.fromDay + Interval.periodMonths months + Interval.periodDays days;/"
tools/assemble.sh
