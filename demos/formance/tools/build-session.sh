#!/bin/bash
# Engine (spp/ledger.spp) + postings/journal/queries (session/src) -> one generated domain "ledger" -> compiled classes + SessionRunner.
set -euo pipefail
cd "$(dirname "$0")/.."
: ${JAVA_HOME:?set JAVA_HOME to a JDK 25}
CLI=${BASIC_CLI_JAR:?set BASIC_CLI_JAR to the S++ Basic CLI jar}
M=${SDK_M2:?set SDK_M2 to a Maven repository with h2, mybatis, jakarta and swagger-annotations}
CP="$CLI:$M/com/h2database/h2/2.2.224/h2-2.2.224.jar:$M/jakarta/annotation/jakarta.annotation-api/2.1.1/jakarta.annotation-api-2.1.1.jar:$M/jakarta/validation/jakarta.validation-api/3.0.2/jakarta.validation-api-3.0.2.jar:$M/io/swagger/core/v3/swagger-annotations/2.2.17/swagger-annotations-2.2.17.jar:$M/org/openapitools/jackson-databind-nullable/0.2.6/jackson-databind-nullable-0.2.6.jar:$M/org/mybatis/mybatis/3.5.15/mybatis-3.5.15.jar"
SS=$(realpath ${SESSION_SRC:-session/src}); G=${GEN:-.scratch/gens}; S=$G-src; rm -rf $G $S; mkdir -p $S
cp spp/ledger.spp $S/; cp $SS/*.spp $SS/*.app $SS/*.phy $S/
"$JAVA_HOME/bin/java" -Djava.io.tmpdir=.scratch -jar "$CLI" generate --source $S --output $G --package demo.ledger --environment testing > $G.generate.log 2>&1 || { grep -iE "error" $G.generate.log | head -20; tail -5 $G.generate.log; exit 1; }
mkdir -p $G/classes
find $G/src/main/java/demo/ledger -name "*.java" ! -name ApiUtil.java ! -name "*Api.java" ! -name "*ApiController.java" > $G/sources
ls session/runner/*.java >> $G/sources 2>/dev/null || true
"$JAVA_HOME/bin/javac" -nowarn -cp "$CP" -d $G/classes @$G/sources
echo "$G/classes:$G/src/main/resources:$SS:$CP" > $G/classpath
