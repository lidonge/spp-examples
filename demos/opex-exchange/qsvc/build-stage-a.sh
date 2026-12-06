#!/usr/bin/env bash
# Stage A of the QService-hosted exchange: compile the accepted OPEX r2 core (r2-core/, from Basic feat/v011-spp-r2 b0cbfde),
# publish its push group as a signed hosted jar, and run order flow through the embedded QService host (QServiceHostMain,
# QService branch feat/hosted-host). Not wired to the web adapter yet.
# Environment: JAVA_HOME (JDK 25), BASIC_CLI_JAR, BASIC_CLASSES (Basic checkout, built), QSVC_CLASSES (QService core/target/classes),
#              QSVC_SPI (qsvc-hosted-spi/target/classes), SDK_M2 (dependency cache), WORK (output directory).
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
J="$JAVA_HOME/bin"; W="${WORK:?}"; mkdir -p "$W"
CPH="$QSVC_CLASSES:$QSVC_SPI:$BASIC_CLASSES/calc-engine/target/classes:$BASIC_CLASSES/amount-expr/target/classes:$BASIC_CLASSES/pushdown-check/target/classes"
JACK=$(find "$SDK_M2/com/fasterxml/jackson" -name "*.jar" | grep -E "jackson-(core|databind|annotations)/" | grep -v sources | tr "\n" ":")
CPH="$CPH:$JACK$SDK_M2/org/slf4j/slf4j-api/2.0.9/slf4j-api-2.0.9.jar"
# source = unchanged r2 core + demo layer (credit custody, grant) + the app file that adds those services to the push group
rm -rf "$W/src" "$W/push-src"; mkdir -p "$W/src"; cp "$here"/r2-core/opexv11.spp "$here"/r2-core/opexv11.phy "$W/src/"; cp "$here"/demo-layer/* "$W/src/"
JAVA_TOOL_OPTIONS="-Dspp.hostedPush.sources=$W/push-src" "$J/java" -jar "$BASIC_CLI_JAR" generate --source "$W/src" --output "$W/gen" --package com.servpp.generated > "$W/generate.log"
mkdir -p "$W/classes"
"$J/javac" --release 25 -g:none -proc:none -cp "$QSVC_SPI:$BASIC_CLASSES/calc-engine/target/classes" -d "$W/classes" "$W/push-src/opexv11/src/spp/gen/opexv11/Push_OrderBook.java"
"$J/java" -cp "$CPH" com.servpp.impl.quantum.hosted.HostedPushSmokeRecorder "$W/push-src/opexv11/push-groups.json" "$W/classes" \
    "$W/push-src/opexv11/group-entrypoints.json" "$here/smoke-spec.json" "$W/smoke.json"
mkdir -p "$W/keys"; "$J/java" "$here/Keys.java" "$W/keys"
"$J/java" -cp "$BASIC_CLI_JAR" com.servpp.generator.hosted.HostedPushPublisher opexv11 r2 "$W/push-src/opexv11/push-groups.json" "$W/classes" \
    "$W/push-src/opexv11/group-entrypoints.json" "$W/smoke.json" "$W/keys/private.der" "$W/group.jar"
cat > "$W/host.properties" <<EOP
domain=opexv11
group=OrderBook
release.jar=$W/group.jar
trust.publicKey=$W/keys/public.der
archive.dir=$W/archive
store=MEMORY
spaces=1
port=0
EOP
echo "host config: $W/host.properties; driver: stagea/StageA.java (args: host.properties ORDERS)"
