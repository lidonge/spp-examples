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
run significant-digits-18 "s/18 - floor/17 - floor/g"
run leap-year-365 "s/366 \* PERCENT/365 * PERCENT/"
run leap-split-by-start-year "s/if \(partEnd.isLeapYear\)/if (partStart.isLeapYear)/"
run weekly-due-date-6-days "s/\(7 \* k \*/(6 * k */"
run monthly-due-date-chained "s/dueDay = loanTerms.disbursementDate \+ \(k \* loanTerms.repaymentEvery\) months/dueDay = startDay + (loanTerms.repaymentEvery) months/"
run daily-30-day-month-31 "s/days = 30 \* loanTerms.repaymentEvery/days = 31 * loanTerms.repaymentEvery/"
run last-instalment-closes-early "s/row.number == n\)/row.number == n - 1)/"
run daily-360-basis-365 "s/DAYS_360 \? 360 :/DAYS_360 ? 365 :/"
run flat-term-one-period-more "s/mul19\(rates.periodic, termPeriods\)/mul19(rates.periodic, termPeriods + 1)/"
run emi-growth-one-more-period "s/\^ n;/^ (n + 1);/"
run emi-zero-rate-one-more-period "s/loanTerms.principal \/ n :/loanTerms.principal \/ (n + 1) :/"
run interest-on-original-principal "s/mul19\(balance, row.periodRate\)/mul19(loanTerms.principal, row.periodRate)/"
