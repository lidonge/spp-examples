#!/bin/bash
# Compile the oracle driver against a built upstream checkout (tools/fetch-upstream.sh). Output: .scratch/oracle
set -euo pipefail
cd "$(dirname "$0")/.."
. tools/env.sh
U=${UPSTREAM:-.scratch/upstream}
CP="$U/target/classes:$(ls $U/target/dependency/*.jar | tr '\n' ':')"
echo "$CP" > .scratch/oracle.classpath
mkdir -p .scratch/oracle
javac -d .scratch/oracle -cp "$CP" oracle/driver/Oracle.java
