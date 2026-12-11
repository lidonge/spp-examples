#!/bin/bash
# tools/run-spp.sh cases/NAME.jsonl OUT.jsonl   (GEN default .scratch/gen)
set -euo pipefail
cd "$(dirname "$0")/.."
. tools/env.sh
G=${GEN:-.scratch/gen}
java -Djava.io.tmpdir=.scratch -cp "$(cat $G/classpath)" XRunner < "$1" > "$2" 2> "$2.log"
