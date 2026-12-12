#!/bin/bash
# Grid strength check (output: evidence/mutants.txt): each mutant is one sed replacement in the assembled spp/payments.spp; the whole grid must catch
# it (differing cases > 0). Needs the environment of tools/build-spp.sh and .scratch/cases.jsonl (tools/assemble.sh, tools/hs_cases.py grid).
# MUT_JOBS mutants run at a time (default 6).
cd "$(dirname "$0")/.."
mkdir -p evidence .scratch/mut
run() { n=$1; name=$2; sedexp=$3; d=.scratch/mut/$n-$name; rm -rf $d; mkdir -p $d/spp; cp spp/payments.app $d/spp/; sed -E "$sedexp" spp/payments.spp > $d/spp/payments.spp
  if cmp -s $d/spp/payments.spp spp/payments.spp; then echo "$name: mutation did not apply" > $d/result; return; fi
  if ! SRC=$d/spp GEN=$d/gen tools/build-spp.sh > /dev/null 2>&1; then echo "$name: build failed" > $d/result; return; fi
  echo "$name: $(python3 tools/difftest.py --gen $d/gen --show 0 | grep -o 'differing cases [0-9]*')" > $d/result; rm -rf $d/gen; }
cat > .scratch/mut/list <<'LIST'
ceil-becomes-floor	s/100\)\.ceil;/100).floor;/
three-decimals-without-KWD	s/ \|\| c == Currency.KWD//
JPY-replaced-by-JOD	s/c == Currency.JPY/c == Currency.JOD/
major-of-3-decimals-by-100	s/money.major = money.minor \/ DECIMAL_BASE \^ money.digits;/money.major = money.minor \/ DECIMAL_BASE ^ min(money.digits, 2);/
base-unit-rounds-down	s/\.roundHalfUp\(TWO_DECIMALS\)/.roundDown(TWO_DECIMALS)/
zero-check-keeps-decimals	s/\? 0 : TWO_DECIMALS;/? TWO_DECIMALS : TWO_DECIMALS;/
minor-rounds-half-up	s/money.minor = money.major \* DECIMAL_BASE \^ money.digits;/money.minor = (money.major * DECIMAL_BASE ^ money.digits).roundHalfUp(0);/
additional-without-order	s/charge.additional = charge.netTotal - charge.order/charge.additional = charge.netTotal/
base-without-previous-tax	s/ \+ charge.prevTaxOnSurcharge//
auto-refunded-not-succeeded	s/s == AttemptStatus.CHARGED \|\| s == AttemptStatus.AUTO_REFUNDED\)/s == AttemptStatus.CHARGED || s == AttemptStatus.AUTHORIZED)/
expired-not-terminal	/attempt.terminal = /,/;/ s/ \|\| s == AttemptStatus.EXPIRED;/;/
merchant-action-no-force-sync	/intent.forceSync/ s/ \|\| s == IntentStatus.REQUIRES_MERCHANT_ACTION//
new-replaced-by-redacted	s/to == PaymentMethodStatus.NEW/to == PaymentMethodStatus.REDACTED/
review-not-denied	/^atomic check checkGate/,/^}/ s/ \|\| s == IntentStatus.REVIEW//g
recurrence-needs-capture	s/allowed = s == IntentStatus.REQUIRES_CUSTOMER_ACTION;/allowed = s == IntentStatus.REQUIRES_CAPTURE;/
intent-failed-for-any-terminal	s/\} else if \(attempt.terminalFailure\) \{/} else if (attempt.terminal) {/
relay-void-ignores-terminal-failure	s/attempt.terminalFailure \|\| s == AttemptStatus.INTEGRITY_FAILURE/s == AttemptStatus.INTEGRITY_FAILURE/
authorization-success-without-success	s/attempt.authorizationSuccess = attempt.success \|\| /attempt.authorizationSuccess = /
update-method-without-authorization	s/attempt.updatePaymentMethod = attempt.authorizationSuccess \|\| /attempt.updatePaymentMethod = attempt.success || /
active-method-for-charged-only	s/s == AttemptStatus.CHARGED \|\| s == AttemptStatus.AUTHORIZED \? PaymentMethodStatus.ACTIVE/s == AttemptStatus.CHARGED ? PaymentMethodStatus.ACTIVE/
tax-on-base-not-surcharge	s/tax.base = charge.surcharge;/tax.base = charge.base;/
trailing-point-kept	s/pct.text = pct.text<:pct.text.length - 1>;/pct.text = pct.text;/
percentage-100-refused	s/#pct.text <= 100/#pct.text < 100/
apply-limit-exclusive	s/pct.base <= 922337203685477/pct.base < 922337203685477/
u32-upper-bound-dropped	s/ \&\& money.minor <= 4294967295//
i64-upper-bound-dropped	s/ \&\& money.minor <= 9223372036854775807//
customer-confirm-same-as-confirm	s/a == PaymentAction.CONFIRM_CUSTOMER \&\& s == /a == PaymentAction.CONFIRM \&\& s == /
processing-void-ignored	s/ \&\& !gate.processingVoid//
LIST
rm -rf .scratch/mut/[0-9]*; n=0
while IFS='	' read -r name sedexp; do
  n=$((n + 1)); while [ $(jobs -r | wc -l) -ge ${MUT_JOBS:-6} ]; do wait -n; done
  run $(printf %02d $n) "$name" "$sedexp" &
done < .scratch/mut/list; wait
{ echo "Mutation check (tools/mutants.sh): each line is one deliberate bug, a sed replacement in spp/payments.spp, followed by the full"
  echo "29,041-case grid. A mutant is caught when at least one case differs."; echo
  for r in .scratch/mut/*/result; do echo "${r%/result}" | sed 's|.*/\([0-9]*\)-.*|\1|' | tr '\n' ' '; cat $r; done | sort -n | cut -d' ' -f2-
  total=$(ls .scratch/mut/*/result | wc -l); caught=$(cat .scratch/mut/*/result | grep -c "differing cases [1-9]")
  echo; echo "$caught of $total caught."; } > evidence/mutants.txt
cat evidence/mutants.txt
