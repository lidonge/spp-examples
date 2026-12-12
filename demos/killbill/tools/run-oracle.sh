#!/bin/bash
# Run the ORIGINAL generator on a case file: tools/run-oracle.sh cases/grid.tsv expected/grid.tsv
set -e
cd "$(dirname "$0")/.."
tools/fetch-upstream.sh; source tools/env.sh
CP=$(ls $KB_JARS/*.jar | tr "\n" ":")
$JAVA_HOME/bin/java -cp "oracle/driver:oracle/build:$CP" Oracle "$1" "$2" 2>&1 | grep -v -E "SLF4J|WARNING"
