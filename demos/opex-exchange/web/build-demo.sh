#!/usr/bin/env bash
# Build the OPEX exchange web demo on QService from the S++ sources.
# Usage: demos/opex-exchange/web/build-demo.sh OUT_DIR
# Environment: BASIC_CLI_JAR (Basic CLI jar), SDK_M2 (Maven repository holding the installed Basic and QService jars, the QService
#              client and tools (com.servpp.distributed qservice-client, qservice-tools) and the small
#              dependency cache), JAVA_HOME (JDK 25), WEBAPP_DIST (optional, output of build-webapp.sh)
# Steps: generate the S++ (r2 exchange core + demo layer) with the push group sources, compile and sign the hosted group release
# (smoke vectors recorded from scripted calls), compile the generated application and the adapter, package everything.
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(cd -- "$here/.." && pwd)"
out="$(realpath -m "${1:?output directory}")"
cli="${BASIC_CLI_JAR:?set BASIC_CLI_JAR}"
m2="${SDK_M2:?set SDK_M2}"
export JAVA_HOME="${JAVA_HOME:?set JAVA_HOME}"
J="$JAVA_HOME/bin"
work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT
V=1.0-SNAPSHOT
platform=()
for a in core qsvc-hosted-spi qsvc-order-book calc-engine amount-expr pushdown-check; do
    f="$m2/com/servpp/$a/$V/$a-$V.jar"; [[ -r "$f" ]] || { echo "missing $f" >&2; exit 2; }; platform+=("$f")
done
client="$m2/com/servpp/distributed/qservice-client/$V/qservice-client-$V.jar"   # QServiceHostedPush (hosted push binding)
[[ -r "$client" ]] || { echo "missing $client" >&2; exit 2; }; platform+=("$client")
tools="$m2/com/servpp/distributed/qservice-tools/$V/qservice-tools-$V.jar"   # hosted push sources (generator hook) + publisher
[[ -r "$tools" ]] || { echo "missing $tools" >&2; exit 2; }
for a in core databind annotations; do   # the newest release only: with several versions in lib/ the oldest one wins
    f="$(find "$m2/com/fasterxml/jackson/core/jackson-$a" -name "jackson-$a-*.jar" | grep -vE -- '-(sources|javadoc|tests)\.jar$|-rc[0-9]' | sort -V | tail -1)"
    [[ -r "$f" ]] || { echo "missing jackson-$a in $m2" >&2; exit 2; }; platform+=("$f")
done
platform+=("$m2/org/slf4j/slf4j-api/2.0.9/slf4j-api-2.0.9.jar")
platform+=("$m2/org/jctools/jctools-core/4.0.7/jctools-core-4.0.7.jar")
platform+=("$m2/org/agrona/agrona/2.7.2/agrona-2.7.2.jar")
deps=(com/h2database/h2/2.2.224/h2-2.2.224.jar jakarta/annotation/jakarta.annotation-api/2.1.1/jakarta.annotation-api-2.1.1.jar
      jakarta/validation/jakarta.validation-api/3.0.2/jakarta.validation-api-3.0.2.jar
      io/swagger/core/v3/swagger-annotations/2.2.17/swagger-annotations-2.2.17.jar
      org/openapitools/jackson-databind-nullable/0.2.6/jackson-databind-nullable-0.2.6.jar org/mybatis/mybatis/3.5.15/mybatis-3.5.15.jar
      com/nimbusds/nimbus-jose-jwt/9.37.3/nimbus-jose-jwt-9.37.3.jar)
cp_arg="$cli"
for d in "${deps[@]}"; do [[ -r "$m2/$d" ]] || { echo "missing $d" >&2; exit 2; }; cp_arg="$cp_arg:$m2/$d"; done
for f in "${platform[@]}"; do cp_arg="$cp_arg:$f"; done

# 1. S++ sources: the unchanged r2 core, the demo layer and the app file that adds the layer's services to the push group
mkdir -p "$work/source"
cp "$root"/qsvc/r2-core/opexv11.spp "$root"/qsvc/r2-core/opexv11.phy "$work/source/"
cp "$root"/qsvc/demo-layer/* "$work/source/"
JAVA_TOOL_OPTIONS="-Dspp.hostedPush.sources=$work/push-src" "$J/java" -Djava.io.tmpdir="$work" -cp "$cli:$tools:$client" com.servpp.sdk.basic.Main generate --source "$work/source" \
    --output "$work/gen" --package demo.opex > "$work/generate.log"
push="$work/push-src/opexv11"

# 2. the signed hosted release: compile the push group, record the smoke vectors, sign
mkdir -p "$work/push-classes" "$work/keys"
"$J/javac" --release 25 -g:none -proc:none -cp "$m2/com/servpp/qsvc-hosted-spi/$V/qsvc-hosted-spi-$V.jar:$m2/com/servpp/calc-engine/$V/calc-engine-$V.jar" \
    -d "$work/push-classes" "$push/src/spp/gen/opexv11/Push_OrderBook.java"
"$J/java" -cp "$(IFS=:; echo "${platform[*]}")" com.servpp.impl.quantum.hosted.HostedPushSmokeRecorder "$push/push-groups.json" "$work/push-classes" \
    "$push/group-entrypoints.json" "$root/qsvc/smoke-spec.json" "$work/smoke.json" > "$work/smoke.log"
"$J/java" "$root/qsvc/Keys.java" "$work/keys"
mkdir -p "$out/qsvc"
"$J/java" -cp "$cli:$tools:$client" com.servpp.generator.hosted.HostedPushPublisher opexv11 r2 "$push/push-groups.json" "$work/push-classes" \
    "$push/group-entrypoints.json" "$work/smoke.json" "$work/keys/private.der" "$work/group.jar" > "$work/publish.log"

# 3. the generated application and the adapter
find "$work/gen/src/main/java/demo/opex" -name '*.java' ! -name ApiUtil.java ! -name '*Api.java' ! -name '*ApiController.java' > "$work/sources"
ls "$here"/java/*.java >> "$work/sources"
mkdir -p "$work/classes"
"$J/javac" -nowarn -cp "$cp_arg" -d "$work/classes" @"$work/sources"
rm -rf "$out"; mkdir -p "$out/lib" "$out/logs" "$out/qsvc"
cp "$work/group.jar" "$out/qsvc/group.jar"; cp "$work/keys/public.der" "$out/qsvc/public.der"
cp -r "$work/gen/src/main/resources/." "$work/classes/" 2>/dev/null || true
mkdir -p "$work/classes/web" "$work/classes/spp"
cp "$here"/static/* "$work/classes/web/"
mkdir -p "$work/classes/guide"
cp "$here"/guide/* "$work/classes/guide/"   # the walkthrough landing page at the exchange root
if [[ -n "${WEBAPP_DIST:-}" ]]; then
    mkdir -p "$work/classes/webapp"
    cp -r "$WEBAPP_DIST/." "$work/classes/webapp/"
    rm -rf "$work/classes/webapp/charting_library" "$work/classes/webapp/datafeeds" "$work/classes/webapp/env.js"
    (cd "$work/classes/webapp" && find . -type f ! -name MANIFEST.txt | sed 's|^\./||' | sort > MANIFEST.txt)
fi
cp "$work"/source/opexv11.spp "$work"/source/demo.spp "$work"/source/opexv11.app "$work"/source/opexv11.phy "$work/classes/spp/"
cp "$root/NOTICE" "$work/classes/NOTICE" 2>/dev/null || true
(cd "$work/classes" && "$J/jar" --create --file "$out/lib/opex-demo.jar" --main-class demo.opexweb.OpexServer .)
cp "$cli" "$out/lib/spp-basic-cli.jar"
for d in "${deps[@]}"; do cp "$m2/$d" "$out/lib/"; done
for f in "${platform[@]}"; do cp "$f" "$out/lib/"; done
cp "$here/logging.properties" "$out/logging.properties"
cp "$here/start.sh" "$out/start.sh"; chmod +x "$out/start.sh"
cp "$here/com.servpp.demo.exchange.plist.template" "$out/"
echo "built $out"
