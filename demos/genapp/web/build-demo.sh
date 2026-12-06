#!/usr/bin/env bash
# Build the GENAPP web demo from the S++ sources: generate with the Basic CLI, compile, assemble a runnable directory.
# Usage: demos/genapp/web/build-demo.sh OUT_DIR
# Environment: BASIC_CLI_JAR (Basic CLI jar), SDK_M2 (dependency cache), JAVA_HOME (JDK 25),
#              UPSTREAM_DIR (checkout of cicsdev/cics-genapp that contains the pinned commit)
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(cd -- "$here/.." && pwd)"
out="$(python3 -c 'import os,sys; print(os.path.abspath(sys.argv[1]))' "${1:?output directory}")"
cli="${BASIC_CLI_JAR:?set BASIC_CLI_JAR}"
m2="${SDK_M2:?set SDK_M2}"
upstream="${UPSTREAM_DIR:?set UPSTREAM_DIR to a checkout of cicsdev/cics-genapp that contains the pinned commit}"
export JAVA_HOME="${JAVA_HOME:?set JAVA_HOME}"
pin=f6f3f4b2580d31b7d8dcc31ce3e3676f4cceaaaa
mkdir -p "$(dirname -- "$out")"
work="$(mktemp -d "$(dirname -- "$out")/.genapp-build.XXXXXXXX")"
trap 'rm -rf -- "$work"' EXIT
deps=(com/h2database/h2/2.2.224/h2-2.2.224.jar jakarta/annotation/jakarta.annotation-api/2.1.1/jakarta.annotation-api-2.1.1.jar
      jakarta/validation/jakarta.validation-api/3.0.2/jakarta.validation-api-3.0.2.jar
      io/swagger/core/v3/swagger-annotations/2.2.17/swagger-annotations-2.2.17.jar
      org/openapitools/jackson-databind-nullable/0.2.6/jackson-databind-nullable-0.2.6.jar org/mybatis/mybatis/3.5.15/mybatis-3.5.15.jar)
cp_arg="$cli"
for d in "${deps[@]}"; do [[ -r "$m2/$d" ]] || { echo "missing $d" >&2; exit 2; }; cp_arg="$cp_arg:$m2/$d"; done
"$JAVA_HOME/bin/java" -Djava.io.tmpdir="$work" -jar "$cli" generate --source "$root/spp" --output "$work/gen" \
    --package pilot.spp --environment testing > "$work/generate.log"
find "$work/gen/src/main/java/pilot/spp" -name '*.java' ! -name ApiUtil.java ! -name '*Api.java' \
    ! -name '*ApiController.java' > "$work/sources"
ls "$root"/runner/*.java "$here"/java/*.java >> "$work/sources"
mkdir -p "$work/classes"
"$JAVA_HOME/bin/javac" -nowarn -cp "$cp_arg" -d "$work/classes" @"$work/sources"
cp -r "$work/gen/src/main/resources/." "$work/classes/" 2>/dev/null || true
mkdir -p "$work/classes/web" "$work/classes/spp"
cp "$here"/static/* "$work/classes/web/"
cp "$root"/spp/*.spp "$work/classes/spp/"
cp "$root/oracle/schema.sql" "$work/classes/schema.sql"
python3 "$here/package-sources.py" "$upstream" "$pin" "$work/classes" "$root"
rm -rf "$out"; mkdir -p "$out/lib" "$out/logs"
(cd "$work/classes" && "$JAVA_HOME/bin/jar" --create --file "$out/lib/genapp-demo.jar" --main-class demo.genapp.DemoServer .)
cp "$cli" "$out/lib/spp-basic-cli.jar"
for d in "${deps[@]}"; do cp "$m2/$d" "$out/lib/"; done
# The runner reads the front-end message resources relative to the working directory.
mkdir -p "$out/app"; cp -r "$root/app/locale" "$out/app/"
cp "$root/LICENSE" "$root/NOTICE" "$out/"
cp "$here/logging.properties" "$out/logging.properties"
cp "$here/start.sh" "$out/start.sh"; chmod +x "$out/start.sh"
cp "$here/com.servpp.demo.genapp.plist.template" "$out/"
echo "built $out"
