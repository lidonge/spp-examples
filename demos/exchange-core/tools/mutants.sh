#!/bin/bash
# Each mutant changes one rule in a copy of spp/ ; the difftest must report differences against the oracle on cases/smoke (206 sequences).
# usage: tools/mutants.sh   (writes evidence/mutants.txt)
set -uo pipefail
cd "$(dirname "$0")/.."
mkdir -p .scratch/mut evidence
OUT=evidence/mutants.txt; : > $OUT
run() {  # name, old, new, file
  local n=$1 f=${4:-xcore.spp}
  rm -rf .scratch/mut/$n; mkdir -p .scratch/mut/$n/spp; cp spp/* .scratch/mut/$n/spp/
  python3 - "$2" "$3" ".scratch/mut/$n/spp/$f" <<'PY'
import sys
old,new,p=sys.argv[1:4]; s=open(p).read()
assert s.count(old)>=1, "pattern not found: "+old
open(p,'w').write(s.replace(old,new))
PY
  [ $? -eq 0 ] || { echo "$n: PATTERN NOT FOUND" | tee -a $OUT; return; }
  SRC=.scratch/mut/$n/spp GEN=.scratch/mut/$n/gen tools/build-spp.sh > .scratch/mut/$n/build.log 2>&1 || { echo "$n: BUILD FAILED" | tee -a $OUT; return; }
  GEN=.scratch/mut/$n/gen tools/run-spp.sh cases/smoke.jsonl .scratch/mut/$n/out.jsonl
  local r; r=$(python3 tools/difftest.py expected/smoke.jsonl .scratch/mut/$n/out.jsonl --show 0 | tail -1)
  echo "$n: $r" | tee -a $OUT
}
run maker-price      "long p = bidFirst ? bid.price : ask.price;" "long p = ask.price;"
run time-priority    "boolean bidFirst = bid.seq < ask.seq;" "boolean bidFirst = bid.seq > ask.seq;"
run fee-sides        "long bidFee = bidFirst ? market.makerFee : market.takerFee;" "long bidFee = bidFirst ? market.takerFee : market.makerFee;"
run fok-partial      "if (need > 0 || (t.kind == OrderKind.FOK_BUDGET && cost > t.budget))" "if (need > 1000000 || (t.kind == OrderKind.FOK_BUDGET && cost > t.budget))"
run fok-budget       "(t.kind == OrderKind.FOK_BUDGET && cost > t.budget)" "(t.kind == OrderKind.FOK_BUDGET && cost > t.budget + 1)"
run no-ioc-release   "t.hold -> t.pay.balance : t.hold - t.paid;" "t.hold -> t.pay.balance : 0;"
run no-nsf           "require(cmd.hold <= pay.balance, Failure.RISK_NSF);" "require(true, Failure.RISK_NSF);"
run cancel-no-refund "rest.hold -> rest.pay.balance : rest.hold;" "rest.hold -> rest.pay.balance : rest.hold - 1;"
run move-keeps-prio  "moved.seq = cmd.seq;" "moved.seq = rest.seq;"
