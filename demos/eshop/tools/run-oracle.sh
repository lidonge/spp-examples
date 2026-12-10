#!/bin/bash
# Run the ORIGINAL Ordering.Domain on a case file: tools/run-oracle.sh cases/grid.jsonl expected/grid.jsonl
set -e
cd "$(dirname "$0")/.."
. tools/env.sh
dotnet oracle/driver/bin/Release/net11.0/Oracle.dll < "$1" > "$2" 2>/dev/null || true
