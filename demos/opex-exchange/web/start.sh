#!/usr/bin/env bash
# Start the OPEX exchange demo on QService. Binds to 127.0.0.1 only. Needs JDK 25.
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
export PORT="${PORT:-18102}"
export DEMO_BASE="${DEMO_BASE:-/demo/exchange}"
# The embedded QService host keeps participant state in memory; DATA_DIR holds its signed-release archive.
if [[ -n "${DATA_DIR:-}" ]]; then mkdir -p "$DATA_DIR"; fi
JAVA="${JAVA_HOME:+$JAVA_HOME/bin/}java"
# The lib/*.jar Jackson goes first: the Basic CLI jar bundles an older Jackson, and lib/* expands in directory order.
jackson="$(ls "$here"/lib/jackson-annotations-*.jar "$here"/lib/jackson-core-*.jar "$here"/lib/jackson-databind-[0-9]*.jar | paste -sd: -)"
exec "$JAVA" -Xmx1g -DQSVC_DIR="$here/qsvc" ${DATA_DIR:+-DDATA_DIR="$DATA_DIR"} \
    -Djava.util.logging.config.file="$here/logging.properties" -Djava.io.tmpdir="${TMPDIR:-/tmp}" -cp "$jackson:$here/lib/*" demo.opexweb.OpexServer
