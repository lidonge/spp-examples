#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
cli=$(realpath "${BASIC_CLI_JAR:?Set BASIC_CLI_JAR to the fresh Basic CLI}")
maven_repo=${SDK_M2:-$HOME/.m2/repository}
source=${1:-spp/loyalty.spp}
build=${2:-.scratch/spp-build}
mkdir -p "$build"
target=$(realpath "$build")
build=$(mktemp -d "$target/run.XXXXXXXX")
mkdir -p "$build"/{source,classes,tmp}
cp "$source" "$build/source/loyalty.spp"
cp app/demo.app app/demo.phy "$build/source/"
if ! java -Djava.io.tmpdir="$build/tmp" -jar "$cli" generate --source "$build/source" \
    --output "$build/generated" --package demo.loyaltyos --environment testing >"$build/generate.log" 2>&1; then
    tail -60 "$build/generate.log"
    exit 1
fi
classpath="$cli"
for dependency in \
    com/h2database/h2/2.2.224/h2-2.2.224 \
    jakarta/annotation/jakarta.annotation-api/2.1.1/jakarta.annotation-api-2.1.1 \
    jakarta/validation/jakarta.validation-api/3.0.2/jakarta.validation-api-3.0.2 \
    io/swagger/core/v3/swagger-annotations/2.2.17/swagger-annotations-2.2.17 \
    org/openapitools/jackson-databind-nullable/0.2.6/jackson-databind-nullable-0.2.6 \
    org/mybatis/mybatis/3.5.15/mybatis-3.5.15 \
    org/springframework/spring-context/6.1.14/spring-context-6.1.14; do
    jar="$maven_repo/$dependency.jar"
    test -f "$jar" || { echo "Missing $jar" >&2; exit 1; }
    classpath="$classpath:$jar"
done
rg --files "$build/generated/src/main/java" -g '*.java' -g '!ApiUtil.java' \
    -g '!*Api.java' -g '!*ApiController.java' | sort >"$build/sources"
printf '%s\n' "$PWD/tools/SppRunner.java" >>"$build/sources"
javac -nowarn -cp "$classpath" -d "$build/classes" @"$build/sources"
printf '%s\n' "$build/classes:$build/generated/src/main/resources:$classpath" >"$build/classpath"
mv "$build/classpath" "$target/classpath"
