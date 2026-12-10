#!/bin/bash
# Mutation check (output: evidence/mutants.txt): each mutant of the assembled S++ must be caught by the difftest (non-zero differing cases).
cd "$(dirname "$0")/.."
mkdir -p evidence; exec > >(tee evidence/mutants.txt)
run() { name=$1; sedexp=$2; d=.scratch/mut-$name; rm -rf $d; mkdir -p $d; cp spp/solidus.app $d/; sed -E "$sedexp" spp/solidus.spp > $d/solidus.spp
  if cmp -s $d/solidus.spp spp/solidus.spp; then echo "$name: mutation did not apply"; return; fi
  SRC=$d GEN=.scratch/gen-mut-$name tools/build-spp.sh > /dev/null 2>&1 || { echo "$name: build failed"; return; }
  echo -n "$name: "; tools/difftest.py --cases .scratch/cases.jsonl --expected .scratch/expected.jsonl --classpath .scratch/gen-mut-$name/classpath --show 0 | tail -1; }
run tax-round-down "s/BigDecimal\(38,2,HALF_UP\) tax = TaxItem.total/BigDecimal(38,2,DOWN) tax = TaxItem.total/"
run dist-parts-sum-all "s/row.ordinal <= Cents.step \&\& row.actionable/row.actionable/"
run tier-lowest "s/row.key > TierPick.key/row.key < TierPick.key/"
run included-not-deducted "s/tax = TaxWork.lineTotal - TaxWork.quotient;/tax = TaxWork.quotient;/"
run exponent-kwd "s/Cur.code ~= KWD \\|\\| Cur.code ~= BHD/Cur.code ~= KWD/"
run flexi-max "s/items = min\(items, FlexiRate.maxItems\)/items = max(items, FlexiRate.maxItems)/"
run cap-missing "s/if \(Cur.rounded > FlatPercent.amount\)/if (Cur.rounded > FlatPercent.amount + 1)/"
run dist-halfup "s/roundHalfEven\(Distribution.prefAmount/roundHalfUp(Distribution.prefAmount/"
