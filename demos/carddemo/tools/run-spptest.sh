#!/usr/bin/env bash
# Requires JDK 25 (JAVA_HOME) and a Basic CLI with spp test support (BASIC_CLI_JAR).
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
export JAVA_HOME="${JAVA_HOME:?Set JAVA_HOME to a JDK 25}"
export PATH="$JAVA_HOME/bin:$PATH"
cli="${BASIC_CLI_JAR:?Set BASIC_CLI_JAR to a Basic CLI with spp test support}"
suites="$(realpath "${1:?Usage: run-spptest.sh SUITES_DIR [Basic test options]}")"
shift
mkdir -p .pilot-scratch
work="$(mktemp -d "$PWD/.pilot-scratch/run-spptest.XXXXXXXX")"
reports="${CARDEMO_SPPT_RESULTS:-}"
if [[ -n "$reports" ]]; then
    mkdir -p "$reports"
    reports="$(realpath "$reports")"
fi
cleanup() {
    if [[ -n "$reports" && -d "$work/project/target/surefire-reports" ]]; then
        find "$work/project/target/surefire-reports" -name 'TEST-*.xml' -exec cp -t "$reports" -- {} +
    fi
    rm -rf -- "$work"
}
trap cleanup EXIT
python3 tools/stage_spptest.py source "$work/source"
java -Djava.io.tmpdir="$work" -jar "$cli" generate --source "$work/source" \
    --output "$work/project" --package demo.carddemo --environment testing
python3 tools/stage_spptest.py project "$work/project" "$suites"
cd "$work/project"
java -Djdk.xml.maxGeneralEntitySizeLimit=67108864 -Djdk.xml.totalEntitySizeLimit=67108864 \
    -jar "$cli" test --functional "$@"
