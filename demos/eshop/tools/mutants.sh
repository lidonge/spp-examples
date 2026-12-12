#!/bin/bash
# Mutation check (output: evidence/mutants.txt): each mutant of the assembled S++ must be caught by the difftest (non-zero differing cases).
# Needs the environment of tools/build-spp.sh and .scratch/cases.jsonl (tools/unpack.sh, tools/es_cases.py grid).
cd "$(dirname "$0")/.."
mkdir -p evidence; exec > evidence/mutants.txt
run() { name=$1; sedexp=$2; d=.scratch/mut-$name; rm -rf $d; mkdir -p $d; cp spp/ordering.app $d/; sed -E "$sedexp" spp/ordering.spp > $d/ordering.spp
  if cmp -s $d/ordering.spp spp/ordering.spp; then echo "$name: mutation did not apply"; return; fi
  SRC=$d GEN=.scratch/gen-mut-$name tools/build-spp.sh > /dev/null 2>&1 || { echo "$name: build failed"; return; }
  echo -n "$name: "; python3 tools/difftest.py --domain ordering --models demo.ordering.ordering.model --app orderingApp --cases .scratch/cases.jsonl --expected .scratch/expected.jsonl --classpath .scratch/gen-mut-$name/classpath --show 0 | tail -1
  rm -rf .scratch/gen-mut-$name .scratch/gen-mut-$name.generate.log; }
run merge-discount-reversed "s/max\(existing.discount, orderLine.discount\)/min(existing.discount, orderLine.discount)/"
run invalid-discount-bound "s/orderLine.discount >= 0/orderLine.discount > 0/"
run cancel-after-shipped "s/ \&\& order.status != OrderStatus.SHIPPED//"
run ship-from-any-state "s/order.status == OrderStatus.PAID, RejectionCode.SHIP_NOT_PAID/order.status != OrderStatus.CANCELLED, RejectionCode.SHIP_NOT_PAID/"
run total-ignores-units "s/order.total \+= line.units \* line.unitPrice/order.total += line.unitPrice/"
run discount-bound-strict "s/orderLine.units >= orderLine.discount/orderLine.units > orderLine.discount/"
run zero-units-allowed "s/orderLine.units > 0, RejectionCode.INVALID_UNITS/orderLine.units >= 0, RejectionCode.INVALID_UNITS/"
run payment-match-by-alias "s/paymentMethods\[token == paymentRequest.token\]/paymentMethods[alias == paymentRequest.alias]/"
run rejected-flag-inverted "s/\.length > 0;/.length == 0;/"
run merge-replaces-units "s/existing.units \+= orderLine.units/existing.units = orderLine.units/"
