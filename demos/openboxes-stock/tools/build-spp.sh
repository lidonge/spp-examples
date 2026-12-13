#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
cli=${BASIC_CLI_JAR:?Set BASIC_CLI_JAR to the freshly built Basic CLI}
build=${OPENBOXES_BUILD:-$PWD/.scratch/spp}
rm -rf "$build/source" "$build/generated" "$build/classes"
mkdir -p "$build"/{source,tmp}
cp "${OPENBOXES_SPP_SOURCE:-$PWD/spp}/"* "$build/source/"
if ! java -Djava.io.tmpdir="$build/tmp" -jar "$cli" generate --source "$build/source" \
    --output "$build/generated" --package demo.openboxes --environment testing > "$build/generate.log" 2>&1; then
    tail -50 "$build/generate.log" >&2
    exit 1
fi
mvn -B -q -T 2 -f tools/dependencies.xml -Dmaven.repo.local="${OPENBOXES_M2:-$HOME/.m2/repository}" \
    org.apache.maven.plugins:maven-dependency-plugin:3.7.1:build-classpath "-Dmdep.outputFile=$build/dependencies"
cp="$cli:$(cat "$build/dependencies")"
mkdir -p "$build/classes"
find "$build/generated/src/main/java/demo/openboxes" -name '*.java' \
    ! -name ApiUtil.java ! -name '*Api.java' ! -name '*ApiController.java' | sort > "$build/sources"
printf '%s\n' "$PWD/tools/SppRunner.java" >> "$build/sources"
javac -J-Djava.io.tmpdir="$build/tmp" -nowarn -cp "$cp" -d "$build/classes" "@$build/sources"
printf '%s\n' "$build/classes:$build/generated/src/main/resources:$cp" > "$build/classpath"
