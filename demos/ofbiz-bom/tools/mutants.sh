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
run thru-date-inclusive "s/row.thruDay > Run.day/row.thruDay >= Run.day/g"
run from-date-exclusive "s/row.fromDay <= Run.day/row.fromDay < Run.day/g"
run scrap-bounds-inclusive "s/Run.nxScrap \+ PERCENT > 0 \&\& Run.nxScrap < PERCENT/Run.nxScrap + PERCENT >= 0 \&\& Run.nxScrap <= PERCENT/"
run scrap-sign-reversed "s/1 \+ Run.nxScrap \/ PERCENT/1 - Run.nxScrap \/ PERCENT/"
run quantity-without-scrap "s/Run.frQty \* Run.chMult \* Run.chScrap/Run.frQty * Run.chMult/"
run depth-quirk-off "s/Run.level <= LEVEL_ONE/Run.level <= 9/"
run tie-break-off "s/if \(ownLines\) \{ tie = row.productIdTo; \}/if (ownLines) { tie = BLANK; }/"
run no-variant-root-fallback "s/if \(Run.bomCount == 0\) \{/if (Run.bomCount == -1) {/"
