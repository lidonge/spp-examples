#!/bin/bash
# S++ -> generated Java -> compiled classes + generic runner.
# Needs BASIC_CLI_JAR (S++ Community CLI), JAVA_HOME (JDK 25), SDK_M2 (Maven repository holding the generated code dependencies).
set -euo pipefail
cd "$(dirname "$0")/.."
export JAVA_HOME=${JAVA_HOME:?set JAVA_HOME to a JDK 25}
CLI=${BASIC_CLI_JAR:?set BASIC_CLI_JAR to the spp-basic-cli jar}
M=${SDK_M2:-$HOME/.m2/repository}
CP="$CLI:$M/com/h2database/h2/2.2.224/h2-2.2.224.jar:$M/jakarta/annotation/jakarta.annotation-api/2.1.1/jakarta.annotation-api-2.1.1.jar:$M/jakarta/validation/jakarta.validation-api/3.0.2/jakarta.validation-api-3.0.2.jar:$M/io/swagger/core/v3/swagger-annotations/2.2.17/swagger-annotations-2.2.17.jar:$M/org/openapitools/jackson-databind-nullable/0.2.6/jackson-databind-nullable-0.2.6.jar:$M/org/mybatis/mybatis/3.5.15/mybatis-3.5.15.jar"
PKG=${PKG:-demo.medusa}; G=${GEN:-.scratch/gen}; SRC=${SRC:-spp}; rm -rf "$G"; mkdir -p .scratch
"$JAVA_HOME/bin/java" -Djava.io.tmpdir=.scratch -jar "$CLI" generate --source "$SRC" --output "$G" --package "$PKG" --environment testing > "$G.generate.log" 2>&1 \
  || { grep -E "error|ERROR" "$G.generate.log" | head -20; tail -5 "$G.generate.log"; exit 1; }
mkdir -p "$G/classes"
find "$G/src/main/java/${PKG//.//}" -name "*.java" ! -name ApiUtil.java ! -name "*Api.java" ! -name "*ApiController.java" > "$G/sources"
echo "$PWD/tools/runner/SppRunner.java" >> "$G/sources"
"$JAVA_HOME/bin/javac" -nowarn -cp "$CP" -d "$G/classes" @"$G/sources"
echo "$G/classes:$G/src/main/resources:$CP" > "$G/classpath"
