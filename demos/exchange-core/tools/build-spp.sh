#!/bin/bash
# S++ -> generated Java -> compiled classes + the sequence runner. SRC (default spp) -> GEN (default .scratch/gen).
set -euo pipefail
cd "$(dirname "$0")/.."
. tools/env.sh
M=$SDK_M2
CP="$BASIC_CLI_JAR:$M/com/h2database/h2/2.2.224/h2-2.2.224.jar:$M/jakarta/annotation/jakarta.annotation-api/2.1.1/jakarta.annotation-api-2.1.1.jar:$M/jakarta/validation/jakarta.validation-api/3.0.2/jakarta.validation-api-3.0.2.jar:$M/io/swagger/core/v3/swagger-annotations/2.2.17/swagger-annotations-2.2.17.jar:$M/org/openapitools/jackson-databind-nullable/0.2.6/jackson-databind-nullable-0.2.6.jar:$M/org/mybatis/mybatis/3.5.15/mybatis-3.5.15.jar"
G=${GEN:-.scratch/gen}; SRC=${SRC:-spp}; rm -rf $G; mkdir -p .scratch
java -Djava.io.tmpdir=.scratch -jar "$BASIC_CLI_JAR" generate --source $SRC --output $G --package demo.xcore --environment develop > $G.generate.log 2>&1 || { grep -E "error|ERROR" $G.generate.log | head -20; tail -5 $G.generate.log; exit 1; }
mkdir -p $G/classes
find $G/src/main/java/demo/xcore -name "*.java" ! -name ApiUtil.java ! -name "*Api.java" ! -name "*ApiController.java" > $G/sources
echo "$PWD/tools/runner/XRunner.java" >> $G/sources
javac -nowarn -cp "$CP" -d $G/classes @$G/sources
echo "$G/classes:$G/src/main/resources:$CP" > $G/classpath
