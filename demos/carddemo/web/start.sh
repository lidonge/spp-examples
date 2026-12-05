#!/usr/bin/env bash
# Start the CardDemo demo. Binds to 127.0.0.1 only. Needs JDK 25.
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
export PORT="${PORT:-18101}"
export DEMO_BASE="${DEMO_BASE:-/demo/carddemo}"
JAVA="${JAVA_HOME:+$JAVA_HOME/bin/}java"
exec "$JAVA" -Xmx512m -Djava.util.logging.config.file="$here/logging.properties" -Djava.io.tmpdir="${TMPDIR:-/tmp}" -cp "$here/lib/*" demo.carddemo.DemoServer
