#!/bin/bash
# spp/payments.spp = declarations + checks + text helpers + the 19 calculates in frag/ + scenarios. FRAGDIR and OUT override.
cd "$(dirname "$0")/.."
OUT=${OUT:-spp}; mkdir -p $OUT; cp parts/payments.app $OUT/payments.app
{ cat parts/decls.spp; echo; cat parts/checks.spp; echo; cat parts/text.spp
  for f in frag/*.spp; do echo; cat ${FRAGDIR:-frag}/$(basename $f); done
  echo; cat parts/scenarios.spp; } > $OUT/payments.spp
