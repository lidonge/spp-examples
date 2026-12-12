#!/bin/bash
# oracle -> S++ calculate engine -> real quantum update settleLegs on the H2 quantum store; compare with the oracle (needs tools/build-spp.sh and cases first)
cd "$(dirname "$0")/.."; N=${1:-grid}
SRC=quantum/src GEN=.scratch/genq tools/build-quantum.sh
python3 tools/ledger_cases.py $N >/dev/null
tools/difftest.py --cases .scratch/cases.jsonl --expected .scratch/expected.jsonl --dump .scratch/engine-$N.jsonl | head -1
python3 tools/quantum_cases.py $N .scratch/engine-$N.jsonl
$JAVA_HOME/bin/java -cp "$(cat .scratch/genq/classpath)" QRunner < .scratch/qcases.jsonl > .scratch/qresults.txt 2> .scratch/q.err
python3 tools/qdiff.py | tee evidence-quantum.txt
python3 tools/bounds-test.py 2>&1 | grep -v "^  \|WARNING\|^Dec" | tee -a evidence-quantum.txt
