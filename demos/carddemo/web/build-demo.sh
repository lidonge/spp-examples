#!/usr/bin/env bash
# Build the CardDemo web demo from the S++ sources: generate with the Basic CLI, compile, assemble a runnable directory.
# Usage: demos/carddemo/web/build-demo.sh OUT_DIR
# Environment: BASIC_CLI_JAR (Basic CLI jar), SDK_M2 (dependency cache), JAVA_HOME (JDK 25), UPSTREAM_DIR (pinned AWS CardDemo checkout)
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(cd -- "$here/.." && pwd)"
out="$(realpath -m "${1:?output directory}")"
cli="${BASIC_CLI_JAR:?set BASIC_CLI_JAR}"
m2="${SDK_M2:?set SDK_M2}"
upstream="${UPSTREAM_DIR:?set UPSTREAM_DIR to a checkout of aws-samples/aws-mainframe-modernization-carddemo at the pinned commit}"
export JAVA_HOME="${JAVA_HOME:?set JAVA_HOME}"
mkdir -p "$(dirname -- "$out")"
work="$(mktemp -d "$(dirname -- "$out")/.carddemo-build.XXXXXXXX")"
trap 'rm -rf -- "$work"' EXIT
deps=(com/h2database/h2/2.2.224/h2-2.2.224.jar jakarta/annotation/jakarta.annotation-api/2.1.1/jakarta.annotation-api-2.1.1.jar
      jakarta/validation/jakarta.validation-api/3.0.2/jakarta.validation-api-3.0.2.jar
      io/swagger/core/v3/swagger-annotations/2.2.17/swagger-annotations-2.2.17.jar
      org/openapitools/jackson-databind-nullable/0.2.6/jackson-databind-nullable-0.2.6.jar org/mybatis/mybatis/3.5.15/mybatis-3.5.15.jar)
cp_arg="$cli"
for d in "${deps[@]}"; do [[ -r "$m2/$d" ]] || { echo "missing $d" >&2; exit 2; }; cp_arg="$cp_arg:$m2/$d"; done
"$JAVA_HOME/bin/java" -Djava.io.tmpdir="$work" -jar "$cli" generate --source "$root/spp" --output "$work/gen" \
    --package demo.carddemo --environment testing > "$work/generate.log"
find "$work/gen/src/main/java/demo/carddemo" -name '*.java' ! -name ApiUtil.java ! -name CarddemoApi.java \
    ! -name CarddemoApiController.java > "$work/sources"
for f in TransactionViewFixture AccountUpdateFixture CardMasterFixture UserSecurityFixture TransactionTypeFixture AuthorizationFraudFixture; do
    echo "$root/runner/$f.java" >> "$work/sources"; done
ls "$here"/java/*.java >> "$work/sources"
mkdir -p "$work/classes"
"$JAVA_HOME/bin/javac" -nowarn -cp "$cp_arg" -d "$work/classes" @"$work/sources"
cp -r "$work/gen/src/main/resources/." "$work/classes/" 2>/dev/null || true
mkdir -p "$work/classes/web" "$work/classes/locale" "$work/classes/spp" "$work/classes/cobol"
cp "$here"/static/* "$work/classes/web/"
cp "$root/app/locale/en.json" "$work/classes/locale/en.json"
cp "$root"/spp/*.spp "$work/classes/spp/"
programs=(app/cbl/COSGN00C.cbl app/cbl/COACTVWC.cbl app/cbl/COCRDLIC.cbl app/cbl/COCRDSLC.cbl app/cbl/COCRDUPC.cbl
          app/cbl/COTRN00C.cbl app/cbl/COTRN01C.cbl app/cbl/COTRN02C.cbl app/cbl/COBIL00C.cbl
          app/app-transaction-type-db2/cbl/COTRTLIC.cbl)
python3 "$here/package-sources.py" "$upstream" 59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e \
    "$work/classes/cobol" "${programs[@]}"
mkdir -p "$work/classes/specs"
for program in "${programs[@]}"; do
    name="${program##*/}"
    cp "$root/specs/${name%.cbl}.json" "$work/classes/specs/"
done
rm -rf "$out"; mkdir -p "$out/lib" "$out/logs"
(cd "$work/classes" && "$JAVA_HOME/bin/jar" --create --file "$out/lib/carddemo-demo.jar" --main-class demo.carddemo.DemoServer .)
cp "$cli" "$out/lib/spp-basic-cli.jar"
for d in "${deps[@]}"; do cp "$m2/$d" "$out/lib/"; done
cp "$here/logging.properties" "$out/logging.properties"
cp "$here/start.sh" "$out/start.sh"; chmod +x "$out/start.sh"
cp "$here/com.servpp.demo.carddemo.plist.template" "$out/"
echo "built $out"
