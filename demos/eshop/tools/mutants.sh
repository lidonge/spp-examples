#!/bin/bash
# Mutation check (output: evidence/mutants.txt): each mutant of the assembled S++ must be caught by the difftest (non-zero differing cases).
# Needs the environment of tools/build-spp.sh and .scratch/cases.jsonl (tools/unpack.sh, tools/es_cases.py grid).
cd "$(dirname "$0")/.."
mkdir -p evidence; exec > >(tee evidence/mutants.txt)
run() { name=$1; sedexp=$2; d=.scratch/mut-$name; rm -rf $d; mkdir -p $d; cp spp/ordering.app $d/; sed -E "$sedexp" spp/ordering.spp > $d/ordering.spp
  if cmp -s $d/ordering.spp spp/ordering.spp; then echo "$name: mutation did not apply"; return; fi
  SRC=$d GEN=.scratch/gen-mut-$name tools/build-spp.sh > /dev/null 2>&1 || { echo "$name: build failed"; return; }
  echo -n "$name: "; python3 tools/difftest.py --domain ordering --models demo.ordering.ordering.model --app orderingApp --cases .scratch/cases.jsonl --expected .scratch/expected.jsonl --classpath .scratch/gen-mut-$name/classpath --show 0 | tail -1
  rm -rf .scratch/gen-mut-$name .scratch/gen-mut-$name.generate.log; }
run merge-discount-reversed "s/LineSearch.newDiscount > row.discount/LineSearch.newDiscount < row.discount/"
run invalid-discount-bound "s/LineSearch.newDiscount >= 0/LineSearch.newDiscount > 0/"
run cancel-after-shipped "s/ \&\& Order.status != OrderStatus.SHIPPED//"
run ship-from-any-state "s/Order.status == OrderStatus.PAID, RejectionCode.SHIP_NOT_PAID/Order.status != OrderStatus.CANCELLED, RejectionCode.SHIP_NOT_PAID/"
run total-ignores-units "s/total = total \+ row.units \* row.unitPrice/total = total + row.unitPrice/"
run discount-bound-strict "s/LineSearch.newTotal >= LineSearch.newDiscount/LineSearch.newTotal > LineSearch.newDiscount/"
run zero-units-allowed "s/LineSearch.newUnits > 0, RejectionCode.INVALID_UNITS/LineSearch.newUnits >= 0, RejectionCode.INVALID_UNITS/"
run payment-match-by-alias "s/method.token == PaymentRequest.token/method.alias == PaymentRequest.alias/"
