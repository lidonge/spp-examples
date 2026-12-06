#!/usr/bin/env bash
# Generate the S++ sources, stage a throwaway test project and run Basic `spp test --functional`.
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cli="${BASIC_CLI_JAR:?Set BASIC_CLI_JAR to an absolute path of a Basic CLI with spp test support}"
suites="$(cd -- "${1:-$here/spptest}" && pwd)"
[[ $# -gt 0 ]] && shift
work="$(mktemp -d "${TMPDIR:-/tmp}/genapp-spptest.XXXXXXXX")"
reports="${GENAPP_SPPT_RESULTS:-}"
if [[ -n "$reports" ]]; then
    mkdir -p "$reports"
    reports="$(cd -- "$reports" && pwd)"
fi
cleanup() {
    if [[ -n "$reports" && -d "$work/project/target/surefire-reports" ]]; then
        find "$work/project/target/surefire-reports" -name 'TEST-*.xml' -exec cp {} "$reports"/ \;
    fi
    rm -rf -- "$work"
}
trap cleanup EXIT
python3 "$here/tools/stage_spptest.py" source "$here/../spp" "$work/source"
java -Djava.io.tmpdir="$work" -jar "$cli" generate --source "$work/source" \
    --output "$work/project" --package demo.genapp --environment testing
python3 "$here/tools/stage_spptest.py" project "$work/project" "$suites"
cd "$work/project"
java -Djdk.xml.maxGeneralEntitySizeLimit=67108864 -Djdk.xml.totalEntitySizeLimit=67108864 \
    -jar "$cli" test --functional "$@"
