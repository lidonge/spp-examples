#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tools/fetch-upstream.sh
repo=${ORACLE_M2:-$HOME/.m2/repository}
build="$PWD/.scratch"
mvn -B -ntp -T 4 -f "$build/upstream/pom.xml" -Dmaven.repo.local="$repo" -DskipTests     compile dependency:build-classpath -DincludeScope=runtime -Dmdep.outputFile="$build/oracle-dependencies"     > "$build/oracle-build.log" 2>&1 || { tail -45 "$build/oracle-build.log"; exit 1; }
cp="$build/upstream/target/classes:$(cat "$build/oracle-dependencies")"
mkdir -p "$build/oracle-classes"
javac -cp "$cp" -d "$build/oracle-classes" oracle/Original.java
printf '%s\n' "$build/oracle-classes:$cp" > "$build/oracle-classpath"
