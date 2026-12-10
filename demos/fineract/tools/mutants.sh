#!/bin/bash
# Mutation check (output: evidence/mutants.txt): each mutant of the assembled S++ must be caught by the difftest (non-zero differing cases).
# Needs the environment of tools/build-spp.sh and .scratch/cases.jsonl (tools/fineract_cases.py grid).
cd "$(dirname "$0")/.."
mkdir -p evidence; exec > evidence/mutants.txt
run() { name=$1; sedexp=$2; d=.scratch/mut-$name; rm -rf $d; mkdir -p $d; cp spp/loan.app $d/; sed -E "$sedexp" spp/loan.spp > $d/loan.spp
  if cmp -s $d/loan.spp spp/loan.spp; then echo "$name: mutation did not apply"; return; fi
  SRC=$d GEN=.scratch/gen-mut-$name tools/build-spp.sh > /dev/null 2>&1 || { echo "$name: build failed"; return; }
  echo -n "$name: "; python3 tools/difftest.py --cases .scratch/cases.jsonl --expected .scratch/expected.jsonl --classpath .scratch/gen-mut-$name/classpath --show 0 | tail -1
  rm -rf .scratch/gen-mut-$name .scratch/gen-mut-$name.generate.log; }
run significant-digits-down "s/(BigDecimal\(38,[0-9]+,)HALF_EVEN(\) x = raw)/\1DOWN\2/"
run leap-year-365 "s/if \(leap\) \{ lastDay = 366; \}/if (leap) { lastDay = 365; }/"
run weekly-due-date-6-days "s/\(DAYS_PER_WEEK \* LoanTerms.repaymentEvery \* k\)/(6 * LoanTerms.repaymentEvery * k)/"
run last-instalment-closes-early "s/row.number == LoanTerms.numberOfRepayments\)/row.number == LoanTerms.numberOfRepayments - 1)/"
run daily-360-basis-365 "s/periodsInYear = 360;/periodsInYear = 365;/"
run flat-term-one-period-more "s/Sig19.value \/ PERCENT_BASE \* termPeriods/Sig19.value \/ PERCENT_BASE * (termPeriods + 1)/"
run emi-growth-one-more-period "s/i < LoanTerms.numberOfRepayments/i <= LoanTerms.numberOfRepayments/"
run interest-on-original-principal "s/Sig19.raw = balanceBefore \* row.periodRate/Sig19.raw = LoanTerms.principal * row.periodRate/"
