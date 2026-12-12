#!/bin/bash
# Run the ORIGINAL Medusa code on a case file: tools/run-oracle.sh cases/grid.jsonl expected/grid.jsonl cases/grid.resolved.jsonl
set -e
cd "$(dirname "$0")/.."
tools/fetch-upstream.sh
export MEDUSA_SRC=${MEDUSA_SRC:-$PWD/.upstream/medusa}
(cd oracle && [ -d node_modules ] || npm install --no-audit --no-fund)
oracle/build.sh
node oracle/oracle.mjs "$@"
