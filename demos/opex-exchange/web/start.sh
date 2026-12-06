#!/usr/bin/env bash
# Start the OPEX exchange demo. Binds to 127.0.0.1 only. Needs JDK 25.
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
export PORT="${PORT:-18102}"
export DEMO_BASE="${DEMO_BASE:-/demo/exchange}"
# DATA_DIR makes the state durable: embedded H2 in file mode, every committed write flushed at once. Unset keeps it in memory.
if [[ -n "${DATA_DIR:-}" ]]; then mkdir -p "$DATA_DIR"; JDBC="jdbc:h2:file:$DATA_DIR/opex;DB_CLOSE_DELAY=-1;WRITE_DELAY=0"; else JDBC="jdbc:h2:mem:opex;DB_CLOSE_DELAY=-1"; fi
JAVA="${JAVA_HOME:+$JAVA_HOME/bin/}java"
exec "$JAVA" -Xmx1g -DJDBC="$JDBC" -Djava.util.logging.config.file="$here/logging.properties" -Djava.io.tmpdir="${TMPDIR:-/tmp}" -cp "$here/lib/*" demo.opexweb.OpexServer
