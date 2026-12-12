#!/bin/bash
# Mutation check (output: evidence/mutants.txt): each mutant of the assembled S++ must be caught by the difftest (non-zero differing cases).
# Needs the environment of tools/build-spp.sh and .scratch/cases.jsonl (tools/unpack.sh, tools/bom_cases.py grid).
cd "$(dirname "$0")/.."
mkdir -p evidence; exec > evidence/mutants.txt
run() { name=$1; sedexp=$2; d=.scratch/mut-$name; rm -rf $d; mkdir -p $d; cp spp/bom.app $d/; sed -E "$sedexp" spp/bom.spp > $d/bom.spp
  if cmp -s $d/bom.spp spp/bom.spp; then echo "$name: mutation did not apply"; return; fi
  SRC=$d GEN=.scratch/gen-mut-$name tools/build-spp.sh > /dev/null 2>&1 || { echo "$name: build failed"; return; }
  echo -n "$name: "; python3 tools/difftest.py --cases .scratch/cases.jsonl --expected .scratch/expected.jsonl --classified .scratch/classified.txt --classpath .scratch/gen-mut-$name/classpath --show 0 | grep "^cases"
  rm -rf .scratch/gen-mut-$name .scratch/gen-mut-$name.generate.log; }
run thru-date-inclusive "s/thruDay > run.day/thruDay >= run.day/g"
run from-date-exclusive "s/fromDay <= run.day/fromDay < run.day/g"
run scrap-bounds-inclusive "s/next.scrap > -100 \&\& next.scrap < 100/next.scrap >= -100 \&\& next.scrap <= 100/"
run scrap-sign-reversed "s/1 \+ next.scrap \/ 100/1 - next.scrap \/ 100/"
run quantity-without-scrap "s/parent.quantity \* child.multiplier \* child.scrap/parent.quantity * child.multiplier/"
run depth-quirk-off "s/parent.depth <= 1/parent.depth <= 9/"
run tie-break-off "s/String tie = ownLines \? line.productIdTo : \"\";/String tie = \"\";/; s/next.seq \&\& ownLines \&\&/next.seq \&\& false \&\&/; s/parent.lastTie = ownLines \?/parent.lastTie = false ?/"
run no-variant-root-fallback "s/variant == null \|\| hasBom/true/"
run no-substituted-lines "s/parent.subst == BLANK \|\| assocs/true || assocs/"
run rule-quantity-ignored "s/rule.quantity > 0 \? rule.quantity/false ? rule.quantity/"
run wips-not-excluded "s/!\(run.excludeWips \&\& part.partType == TYPE_WIP\)/true/"
run single-level-explored "s/done: run.mode != 0/done: false/"
