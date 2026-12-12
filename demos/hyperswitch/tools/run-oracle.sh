#!/bin/bash
# Run the ORIGINAL functions on a case file: tools/run-oracle.sh cases/grid.jsonl expected/grid.jsonl
set -e
cd "$(dirname "$0")/.."
. tools/env.sh
"$CARGO_TARGET_DIR/release/hs-oracle" < "$1" > "$2"
