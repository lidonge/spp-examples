#!/bin/bash
# Mutation check of the engine difftest (all grid cases): each mutant of spp/ledger.spp must produce differences.
cd "$(dirname "$0")/.."; N=${1:-grid}
python3 tools/ledger_cases.py $N >/dev/null
mut() { local name=$1 from=$2 to=$3; local d=.scratch/mut-$name; rm -rf $d; cp -r spp $d
  python3 -c "import sys;p=sys.argv[1];s=open(p).read();assert sys.argv[2] in s,sys.argv[2];open(p,\"w\").write(s.replace(sys.argv[2],sys.argv[3],1))" $d/ledger.spp "$from" "$to"
  printf "%-26s " $name; SRC=$d GEN=.scratch/gen-mut tools/build-spp.sh >/dev/null 2>&1 || { echo "build failed"; return; }
  tools/difftest.py --cases .scratch/cases.jsonl --expected .scratch/expected.jsonl --classpath .scratch/gen-mut/classpath --show 0 | head -1; }
mut overdraft-ignored        "balance.amount + node.limit" "balance.amount"
mut world-limited            "node.overdraft != Overdraft.UNBOUNDED && node.account != WORLD" "node.overdraft != Overdraft.UNBOUNDED"
mut cap-ignored              "max(0, min(outer.arg, outer.cap))" "outer.arg"
mut clause-max-ignored       "max(0, min(node.cap, outer.left))" "outer.left"
mut zero-clause-not-skipped  "outer.kind == NodeKind.DST_INORDER && node.arg == 0" "outer.kind == NodeKind.DST_INORDER && node.arg < 0"
mut allot-short-not-failed   "outer.kind == NodeKind.SRC_ALLOT)" "outer.kind == NodeKind.DST_ALLOT)"
mut allot-sum-below-one-ok   "remainings == 0 && num < den" "remainings == 0 && num < 0"
mut duplicate-remaining-ok   "remainings > 1" "remainings > 2"
mut no-rounding-remainder    "item.arg += 1;" "item.arg += 0;"
mut postings-not-merged      "postings.length > before && " "postings.length < 0 && "
mut kept-makes-posting       "if (node.kind == NodeKind.DST_ACCOUNT) {" "if (node.kind != NodeKind.DST_INORDER) {"
