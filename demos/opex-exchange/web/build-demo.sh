#!/usr/bin/env bash
# Build the OPEX exchange web demo from the S++ sources.
# Usage: demos/opex-exchange/web/build-demo.sh OUT_DIR
# Environment: BASIC_CLI_JAR (Basic CLI jar), SDK_M2 (dependency cache), JAVA_HOME (JDK 25)
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(cd -- "$here/.." && pwd)"
out="$(realpath -m "${1:?output directory}")"
cli="${BASIC_CLI_JAR:?set BASIC_CLI_JAR}"
m2="${SDK_M2:?set SDK_M2}"
export JAVA_HOME="${JAVA_HOME:?set JAVA_HOME}"
work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT
deps=(com/h2database/h2/2.2.224/h2-2.2.224.jar jakarta/annotation/jakarta.annotation-api/2.1.1/jakarta.annotation-api-2.1.1.jar
      jakarta/validation/jakarta.validation-api/3.0.2/jakarta.validation-api-3.0.2.jar
      io/swagger/core/v3/swagger-annotations/2.2.17/swagger-annotations-2.2.17.jar
      org/openapitools/jackson-databind-nullable/0.2.6/jackson-databind-nullable-0.2.6.jar org/mybatis/mybatis/3.5.15/mybatis-3.5.15.jar)
cp_arg="$cli"
for d in "${deps[@]}"; do [[ -r "$m2/$d" ]] || { echo "missing $d" >&2; exit 2; }; cp_arg="$cp_arg:$m2/$d"; done
mkdir -p "$work/source"
cp "$root"/spp/opex.spp "$root"/spp/opex.app "$work/source/"
sed 's|\${JDBC}|jdbc:h2:mem:opex;DB_CLOSE_DELAY=-1|' "$root/spp/opex.phy" > "$work/source/opex.phy"
"$JAVA_HOME/bin/java" -Djava.io.tmpdir="$work" -jar "$cli" generate --source "$work/source" --output "$work/gen" \
    --package demo.opex --environment develop > "$work/generate.log"
find "$work/gen/src/main/java/demo/opex" -name '*.java' ! -name ApiUtil.java ! -name OpexApi.java ! -name OpexApiController.java > "$work/sources"
ls "$here"/java/*.java >> "$work/sources"
mkdir -p "$work/classes"
"$JAVA_HOME/bin/javac" -nowarn -cp "$cp_arg" -d "$work/classes" @"$work/sources"
rm -rf "$out"; mkdir -p "$out/lib" "$out/logs"
cp -r "$work/gen/src/main/resources/." "$work/classes/" 2>/dev/null || true
mkdir -p "$work/classes/web" "$work/classes/spp"
cp "$here"/static/* "$work/classes/web/"
cp "$root"/spp/opex.spp "$root"/spp/opex.app "$work/classes/spp/"
cp "$work/source/opex.phy" "$work/classes/spp/opex.phy"
cp "$root/NOTICE" "$work/classes/NOTICE" 2>/dev/null || true
(cd "$work/classes" && "$JAVA_HOME/bin/jar" --create --file "$out/lib/opex-demo.jar" --main-class demo.opexweb.OpexServer .)
cp "$cli" "$out/lib/spp-basic-cli.jar"
for d in "${deps[@]}"; do cp "$m2/$d" "$out/lib/"; done
cp "$here/logging.properties" "$out/logging.properties"
cp "$here/start.sh" "$out/start.sh"; chmod +x "$out/start.sh"
cp "$here/com.servpp.demo.exchange.plist.template" "$out/"
echo "built $out"
