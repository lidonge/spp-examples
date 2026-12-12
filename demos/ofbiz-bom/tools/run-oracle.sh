#!/bin/bash
# Run the ORIGINAL BOMTree/BOMNode on a case file: tools/run-oracle.sh cases/grid.jsonl expected/grid.jsonl (after tools/build-oracle.sh)
set -e
cd "$(dirname "$0")/.."
. tools/env.sh
CP=$(grep -v -E "sources|javadoc" $OFB_WORK/gr/cp.txt | tr "\n" ":")
$JAVA_HOME/bin/java -XX:-OmitStackTraceInFastThrow -cp "oracle/driver:oracle/build:$OFB_SRC/framework/base/config:$OFB_SRC/framework/entity/config:$CP" Oracle "$1" "$2" 2>&1 | grep -v -E "SLF4J|WARNING|^[0-9:. ]+(INFO|WARN)" || true
