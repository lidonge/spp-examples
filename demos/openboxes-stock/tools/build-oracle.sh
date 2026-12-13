#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
scratch="$PWD/.scratch/oracle"
mkdir -p "$scratch"/{tmp,classes,source}
upstream=$(tools/fetch-upstream.sh)
python3 oracle/upstream.py "$upstream" "$scratch/source"
mvn -B -q -T 2 -f tools/dependencies.xml -Dmaven.repo.local="${OPENBOXES_M2:-$HOME/.m2/repository}" \
    org.apache.maven.plugins:maven-dependency-plugin:3.7.1:build-classpath "-Dmdep.outputFile=$scratch/classpath"
"${ORACLE_JAVA:-/usr/lib/jvm/java-11-openjdk-amd64/bin/java}" -Djava.io.tmpdir="$scratch/tmp" \
    -cp "$(cat "$scratch/classpath")" org.codehaus.groovy.tools.FileSystemCompiler --encoding UTF-8 \
    -d "$scratch/classes" "$scratch/source/"*.groovy oracle/*.groovy
