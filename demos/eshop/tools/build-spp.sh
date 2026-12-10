#!/bin/bash
# S++ -> generated Java -> compiled classes + the generic runner.
# Needs JAVA_HOME (JDK 25), BASIC_CLI_JAR (S++ Community CLI jar) and SDK_M2 (a Maven repository holding the jars below).
set -euo pipefail
cd "$(dirname "$0")/.."
: "${JAVA_HOME:?set JAVA_HOME}" "${BASIC_CLI_JAR:?set BASIC_CLI_JAR}"
M=${SDK_M2:-$HOME/.m2/repository}
CP="$BASIC_CLI_JAR"
for j in com/h2database/h2/2.2.224/h2-2.2.224.jar jakarta/annotation/jakarta.annotation-api/2.1.1/jakarta.annotation-api-2.1.1.jar \
         jakarta/validation/jakarta.validation-api/3.0.2/jakarta.validation-api-3.0.2.jar io/swagger/core/v3/swagger-annotations/2.2.17/swagger-annotations-2.2.17.jar \
         org/openapitools/jackson-databind-nullable/0.2.6/jackson-databind-nullable-0.2.6.jar org/mybatis/mybatis/3.5.15/mybatis-3.5.15.jar; do
  [ -f "$M/$j" ] || { echo "missing $M/$j" >&2; exit 1; }; CP="$CP:$M/$j"
done
G=${GEN:-.scratch/gen}; SRC=${SRC:-spp}; rm -rf $G; mkdir -p .scratch
"$JAVA_HOME/bin/java" -Djava.io.tmpdir=.scratch -jar "$BASIC_CLI_JAR" generate --source $SRC --output $G --package demo.ordering --environment testing > $G.generate.log 2>&1 || { grep -E "error|ERROR" $G.generate.log | head -20; tail -5 $G.generate.log; exit 1; }
mkdir -p $G/classes
find $G/src/main/java/demo/ordering -name "*.java" ! -name ApiUtil.java ! -name "*Api.java" ! -name "*ApiController.java" > $G/sources
echo "$PWD/tools/runner/SppRunner.java" >> $G/sources
"$JAVA_HOME/bin/javac" -nowarn -cp "$CP" -d $G/classes @$G/sources
echo "$G/classes:$G/src/main/resources:$CP" > $G/classpath
