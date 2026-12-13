#!/bin/bash
# The whole comparison: 6,000 seeded carts and 12 hand cases through the original PHP and through the generated S++ (output: evidence/difftest.txt).
# Needs tools/setup-oracle.sh once, tools/build-spp.sh, docker, JAVA_HOME and BASIC_CLI_JAR.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .scratch/cases .scratch/expected evidence
python3 tools/gen-cases.py 6000 20261207 > .scratch/cases/grid.jsonl
cp cases/hand.jsonl .scratch/cases/hand.jsonl
{
for n in hand grid; do
  tools/run-oracle.sh .scratch/cases/$n.jsonl .scratch/expected/$n.jsonl
  python3 tools/sylius_cases.py $n
  [ $n = hand ] && echo -n "hand: "
  tools/difftest.py --cases .scratch/cases.jsonl --expected .scratch/expected.jsonl | tail -1
done
} | tee evidence/difftest.txt
