#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
unit=${1:?usage: build-spp.sh UNIT [SOURCE] [BUILD_DIR]}
source=${2:-spp/$unit.spp}
build=${3:-$PWD/.scratch/$unit}
cli=${BASIC_CLI_JAR:?set BASIC_CLI_JAR to the fresh Basic CLI}
repo=${SDK_M2:-$HOME/.m2/repository}
cp=$cli
for dep in com/h2database/h2/2.2.224/h2-2.2.224 \
    jakarta/annotation/jakarta.annotation-api/2.1.1/jakarta.annotation-api-2.1.1 \
    jakarta/validation/jakarta.validation-api/3.0.2/jakarta.validation-api-3.0.2 \
    io/swagger/core/v3/swagger-annotations/2.2.17/swagger-annotations-2.2.17 \
    org/openapitools/jackson-databind-nullable/0.2.6/jackson-databind-nullable-0.2.6 \
    org/mybatis/mybatis/3.5.15/mybatis-3.5.15; do
    cp="$cp:$repo/$dep.jar"
done
case "$unit" in rating|endorsement|claim) ;; *) exit 2 ;; esac
mkdir -p "$build"/{source,tmp}
rm -rf "$build/generated" "$build/classes"
cp "$source" "$build/source/unit.spp"
cp app/base.app app/"$unit".app "$build/source/"
if [[ -f app/$unit.phy ]]; then cp "app/$unit.phy" "$build/source/"; fi
java -Djava.io.tmpdir="$build/tmp" -jar "$cli" generate --source "$build/source" --output "$build/generated" \
    --package demo.claimpilot --environment testing > "$build/generate.log" 2>&1 \
    || { tail -45 "$build/generate.log"; exit 1; }
mkdir -p "$build/classes"
find "$build/generated/src/main/java/demo/claimpilot" -name '*.java' ! -name ApiUtil.java ! -name '*Api.java' \
    ! -name '*ApiController.java' | sort > "$build/sources"
printf '%s\n' "$PWD/tools/SppRunner.java" >> "$build/sources"
javac -nowarn -cp "$cp" -d "$build/classes" "@$build/sources"
printf '%s\n' "$build/classes:$build/generated/src/main/resources:$cp" > "$build/classpath"
