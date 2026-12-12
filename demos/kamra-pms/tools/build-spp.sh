#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
cli=$(realpath "${BASIC_CLI_JAR:?Set BASIC_CLI_JAR to the fresh Basic CLI jar}")
repo=${SDK_M2:-$HOME/.m2/repository}
build=$(realpath -m "${BUILD_DIR:-.scratch/build}")
fragments=${1:-spp}
mkdir -p "$build/source" "$build/tmp"
for unit in inventory pricing cancellation folio; do
    cat "parts/$unit.spp" "$fragments/$unit.spp" > "$build/source/$unit.spp"
done
cp app/deployment.app app/hotel.app app/hotel.phy "$build/source/"
jvm=(-XX:ActiveProcessorCount=2 "-Djava.io.tmpdir=$build/tmp")
rm -rf "$build/generated" "$build/classes"
unset JAVA_TOOL_OPTIONS
if ! java "${jvm[@]}" -jar "$cli" generate --source "$build/source" \
    --output "$build/generated" --package demo.wave3 --environment testing > "$build/generate.log" 2>&1; then
    tail -65 "$build/generate.log"
    exit 1
fi

classpath=$cli
for dependency in \
    com/h2database/h2/2.2.224/h2-2.2.224 \
    jakarta/annotation/jakarta.annotation-api/2.1.1/jakarta.annotation-api-2.1.1 \
    jakarta/validation/jakarta.validation-api/3.0.2/jakarta.validation-api-3.0.2 \
    io/swagger/core/v3/swagger-annotations/2.2.17/swagger-annotations-2.2.17 \
    org/openapitools/jackson-databind-nullable/0.2.6/jackson-databind-nullable-0.2.6 \
    org/mybatis/mybatis/3.5.15/mybatis-3.5.15 \
    org/springframework/spring-context/6.1.14/spring-context-6.1.14 \
    com/fasterxml/jackson/datatype/jackson-datatype-jsr310/2.17.2/jackson-datatype-jsr310-2.17.2; do
    if [[ ! -r "$repo/$dependency.jar" ]]; then
        printf 'Missing dependency: %s\n' "$repo/$dependency.jar" >&2
        exit 1
    fi
    classpath="$classpath:$repo/$dependency.jar"
done

# Include the PHY adapter in both the generated project and the difftest build.
adapter="$build/generated/src/main/java/hotel/KamraFeeNumbers.java"
install -D -m 644 app/KamraFeeNumbers.java "$adapter"
mkdir -p "$build/classes"
find "$build/generated/src/main/java/demo/wave3" -name '*.java' \
    ! -name ApiUtil.java ! -name '*Api.java' ! -name '*ApiController.java' | sort > "$build/sources"
printf '%s\n' "$adapter" "$PWD/tools/SppRunner.java" >> "$build/sources"
javac -J-XX:ActiveProcessorCount=2 -nowarn -cp "$classpath" -d "$build/classes" "@$build/sources"
printf '%s\n' "$build/classes:$build/generated/src/main/resources:$classpath" > "$build/classpath"
