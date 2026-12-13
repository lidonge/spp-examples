#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
scratch="$PWD/.scratch/oracle"
exec "${ORACLE_JAVA:-/usr/lib/jvm/java-11-openjdk-amd64/bin/java}" -Duser.timezone=UTC -Djava.io.tmpdir="$scratch/tmp" \
    -cp "$scratch/classes:$(cat "$scratch/classpath")" org.pih.warehouse.inventory.Oracle
