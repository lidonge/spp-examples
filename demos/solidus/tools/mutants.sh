#!/bin/bash
# Mutation check (output: evidence/mutants.txt): each mutant of the assembled S++ must be caught by the difftest (non-zero differing cases).
cd "$(dirname "$0")/.."
mkdir -p evidence; exec > >(tee evidence/mutants.txt)
run() { name=$1; sedexp=$2; d=.scratch/mut-$name; rm -rf $d; mkdir -p $d; cp spp/solidus.app $d/; sed -E "$sedexp" spp/solidus.spp > $d/solidus.spp
  if cmp -s $d/solidus.spp spp/solidus.spp; then echo "$name: mutation did not apply"; return; fi
  SRC=$d GEN=.scratch/gen-mut-$name tools/build-spp.sh > /dev/null 2>&1 || { echo "$name: build failed"; return; }
  echo -n "$name: "; tools/difftest.py --cases .scratch/cases.jsonl --expected .scratch/expected.jsonl --classpath .scratch/gen-mut-$name/classpath --show 0 | tail -1; }
run tax-round-down "s/(taxRate.included \? taxRate.amount .*\))\.roundHalfUp\(TAX_PLACES\)/\1.roundDown(TAX_PLACES)/"
run dist-parts-sum-all "s/^ *partsSum -= part;$//"
run tier-lowest "s/tier.key <= tieredFlat.amount \&\& tier.key > reached/tier.key <= tieredFlat.amount \&\& reached == 0/"
run tier-pct-strict "s/tier.key <= tieredPct.itemTotal/tier.key < tieredPct.itemTotal/"
run included-not-deducted "s/total - total \/ \(1 \+ taxRate.amount\)/total \/ (1 + taxRate.amount)/"
run exponent-kwd "s/cur.code ~= KWD \|\| cur.code ~= BHD/cur.code ~= KWD/"
run flexi-max "s/min\(flexiRate.quantity, flexiRate.maxItems\)/max(flexiRate.quantity, flexiRate.maxItems)/"
run cap-missing "s/cur.exponent\), flatPercent.amount\)/cur.exponent), flatPercent.amount + 1)/"
run dist-halfup "s/(distribution.prefAmount \* 10 \^ cur.exponent\))\.roundHalfEven\(0\)/\1.roundHalfUp(0)/"
run dist-zero-parts-kept "s/allZero \? 1 : item.amount/item.amount/"
run dist-any-currency "s/ \&\& target.currency ~= distribution.prefCurrency//"
run dist-target-off-by-one "s/while \(step > target.position\)/while (step > target.position + 1)/"
run zone-inactive-counted "s/zoneRate.active \&\& //"
run order-any-category "s/if \(item.category in taxRate.categories\)/if (item.category > 0)/"
run itemtotal-gte-as-gt "s/RuleOperator.GTE \&\&/RuleOperator.GT \&\&/"
run minqty-all-lines "s/if \(line.actionable\)/if (line.quantity >= 0)/"
run flat-rate-no-object "s/flatRate.hasObject \&\& //"
