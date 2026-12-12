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
run "fixed-30-day proration ignores the month change" prorate "s/proration.toDay.month != proration.fromDay.month/false/"
run "leading proration measured forwards from the start" prorate "s/if (proration.trailing)/if (true)/"
run "first bill cycle date may equal the start" intervalDetail "s/if (interval.first < start)/if (interval.first <= start)/"
run "no month-end clipping of the bill cycle day" intervalDetail "s/(min(interval.billCycleDay, start.daysInMonth) - 1)/(interval.billCycleDay - 1)/"
run "bill cycle day not restored after a short month" advance "s/if (interval.months > 0)/if (false)/"
run "a bill cycle date on the target day not reached" intervalDetail "s/while (interval.cycle <= target)/while (interval.cycle < target)/"
run "in-advance billing ignores the end" intervalDetail "s/end != null \&\& end < next ? end : next/next/"
run "in-arrear billed before the first bill cycle date" intervalDetail "s/!greedy \&\& target < interval.first \&\& end != target/false/"
run "greedy in-arrear always extends to the next date" intervalDetail "s/greedy \&\& last != target ? next : last/greedy ? next : last/"
run "greedy in-arrear caps the end at the target" intervalDetail "s/(greedy ? next : target)/target/"
run "leading item with a zero share dropped" billInterval "s/proration.ratio > 0 || proration.toDay == end/proration.ratio > 0/"
run "a whole period ending on the effective end not billed" billInterval "s/while (interval.cycle <= interval.billedTo)/while (interval.cycle < interval.billedTo)/"
run "no trailing proration" billInterval "s/if (interval.billedTo > last)/if (false)/"
run "amount rounded down instead of half-up" billInterval "s/roundHalfUp(/roundDown(/g"
run "fixed item kept when replaced on the same day" linkEvents "s/previousBilled.replacedSameDay = previousBilled.effectiveDay == event.effectiveDay;/previousBilled.replacedSameDay = false;/"
run "fixed trial item given no end" billFixed "s/if (event.recurringPrice == null/if (false \&\& event.recurringPrice == null/"
tools/assemble.sh
