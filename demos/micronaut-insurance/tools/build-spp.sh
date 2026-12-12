#!/usr/bin/env bash
# Generate and compile the S++ insurance domain. Usage: build-spp.sh [source-dir] [build-dir]
set -euo pipefail
cd "$(dirname "$0")/.."
cli=${BASIC_CLI_JAR:?Set BASIC_CLI_JAR to the fresh Basic CLI}
repo=${SDK_M2:?Set SDK_M2 to a Maven repository that holds the generated code dependencies}
source=${1:-spp}
build=${2:-"$PWD/.scratch/spp"}
rm -rf -- "$build/generated" "$build/classes"
mkdir -p "$build/tmp" "$build/classes"
cp=$cli
for dep in \
    com/h2database/h2/2.2.224/h2-2.2.224 \
    jakarta/annotation/jakarta.annotation-api/2.1.1/jakarta.annotation-api-2.1.1 \
    jakarta/validation/jakarta.validation-api/3.0.2/jakarta.validation-api-3.0.2 \
    io/swagger/core/v3/swagger-annotations/2.2.17/swagger-annotations-2.2.17 \
    org/openapitools/jackson-databind-nullable/0.2.6/jackson-databind-nullable-0.2.6 \
    org/mybatis/mybatis/3.5.15/mybatis-3.5.15 \
    org/springframework/spring-context/6.1.14/spring-context-6.1.14; do
    test -r "$repo/$dep.jar"
    cp="$cp:$repo/$dep.jar"
done
if ! java -Djava.io.tmpdir="$build/tmp" -jar "$cli" generate --source "$source" \
    --output "$build/generated" --package "${SPP_PACKAGE:-demo.insure}" --environment testing > "$build/generate.log" 2>&1; then
    tail -35 "$build/generate.log"
    exit 1
fi
find "$build/generated/src/main/java/$(echo "${SPP_PACKAGE:-demo.insure}" | tr . /)" -name '*.java' \
    ! -name ApiUtil.java ! -name '*Api.java' ! -name '*ApiController.java' | sort > "$build/sources"
printf '%s\n' "${SPP_RUNNER:-$PWD/tools/SppRunner.java}" >> "$build/sources"
javac -nowarn -cp "$cp" -d "$build/classes" "@$build/sources"
printf '%s\n' "$build/classes:$build/generated/src/main/resources:$cp" > "$build/classpath"
