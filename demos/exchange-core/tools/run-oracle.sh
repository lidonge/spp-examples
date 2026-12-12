#!/bin/bash
# tools/run-oracle.sh cases/NAME.txt expected/NAME.jsonl : record exchange-core's own answers
set -euo pipefail
cd "$(dirname "$0")/.."
. tools/env.sh
java -Djava.io.tmpdir=.scratch -cp ".scratch/oracle:$(cat .scratch/oracle.classpath)" Oracle < "$1" > "$2" 2> "$2.log"
