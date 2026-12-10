#!/bin/bash
# Run the ORIGINAL generators on a case file: tools/run-oracle.sh cases/grid.tsv expected/grid.tsv (after tools/build-oracle.sh)
set -e
cd "$(dirname "$0")/.."
. tools/env.sh
mkdir -p "$(dirname "$2")"
"$JAVA_HOME/bin/java" -XX:+EnableDynamicAgentLoading -cp "oracle/driver:oracle/build:$(cat $FINERACT_CP)" Oracle "$1" "$2" 2>&1 | grep -v -E "WARNING|ical4j|Sharing" || true
