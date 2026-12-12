#!/bin/bash
# spp/payments.spp = declarations + checks + the calculates in frag/ + scenarios. OUT overrides the output directory.
cd "$(dirname "$0")/.."
OUT=${OUT:-spp}; mkdir -p $OUT; cp parts/payments.app $OUT/payments.app
{ cat parts/decls.spp; echo; cat parts/checks.spp
  for f in frag/*.spp; do echo; cat $f; done
  echo; cat parts/scenarios.spp; } > $OUT/payments.spp
