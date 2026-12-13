#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
build=${OPENBOXES_BUILD:-$PWD/.scratch/spp}
exec java -Djava.io.tmpdir="$build/tmp" -cp "$(cat "$build/classpath")" SppRunner
