#!/bin/bash
# Grid strength check: each mutant is one accepted fragment with one replacement; the whole grid must catch it (differing cases > 0).
# Needs the environment of tools/build-spp.sh; run tools/hs_cases.py grid first. Output: evidence/mutants.txt
cd "$(dirname "$0")/.."
mkdir -p evidence .scratch/mut; : > evidence/mutants.txt
m() { u=$1; rm -rf .scratch/mut/frag; cp -r frag .scratch/mut/frag; sed -i -e "$2" .scratch/mut/frag/$u.spp
  if cmp -s .scratch/mut/frag/$u.spp frag/$u.spp; then echo "$u [$2] NOT APPLIED" | tee -a evidence/mutants.txt; return; fi
  FRAGDIR=.scratch/mut/frag OUT=.scratch/mut/spp tools/assemble.sh
  out=$(SRC=.scratch/mut/spp GEN=.scratch/mut/gen tools/build-spp.sh > /dev/null 2>&1 && python3 tools/difftest.py --gen .scratch/mut/gen --show 0 | grep -o "differing cases [0-9]*")
  echo "$u [$2] -> ${out:-build failed}" | tee -a evidence/mutants.txt; }
m ceilPercentage 's/ceil(/floor(/'
m currencyDigits 's/ || Money.currency == Currency.KWD//'
m currencyDigits 's/Currency.JPY/Currency.JOD/'
m majorFromMinor 's/UNITS_PER_1000/UNITS_PER_100/'
m baseUnitFromMinor 's/roundHalfUp/roundDown/'
m baseUnitFromMinor 's/Money.scale = 0;/Money.scale = 2;/'
m minorOfMajor 's/roundDown(/roundHalfUp(/'
m chargeTotals 's/Charge.additional = Charge.netTotal - Charge.order/Charge.additional = Charge.netTotal/'
m chargeBase 's/ + Charge.prevTaxOnSurcharge//'
m attemptIntent 's/AttemptStatus.AUTO_REFUNDED/AttemptStatus.AUTHORIZED/'
m attemptFlags 's/ || AttemptState.status == AttemptStatus.EXPIRED//'
m intentFlags 's/ || IntentState.status == IntentStatus.REQUIRES_MERCHANT_ACTION//'
m pmCanTransition 's/PaymentMethodStatus.NEW/PaymentMethodStatus.REDACTED/'
m gateDenyList 's/ || PaymentGate.status == IntentStatus.REVIEW//'
m gateAllowList 's/PaymentGate.status == IntentStatus.REQUIRES_CUSTOMER_ACTION;/PaymentGate.status == IntentStatus.REQUIRES_CAPTURE;/'
