#!/usr/bin/env bash
# Compile the original classes (Lombok, MVEL, JPA annotations from Maven Central) with the driver.
set -euo pipefail
cd "$(dirname "$0")/.."
tools/fetch-upstream.sh
jars=.scratch/jars
mkdir -p "$jars"
central=https://repo1.maven.org/maven2
for artifact in \
    com/fasterxml/jackson/core/jackson-annotations/2.15.4/jackson-annotations-2.15.4 \
    com/fasterxml/jackson/core/jackson-core/2.15.4/jackson-core-2.15.4 \
    com/fasterxml/jackson/core/jackson-databind/2.15.4/jackson-databind-2.15.4 \
    javax/persistence/javax.persistence-api/2.2/javax.persistence-api-2.2 \
    org/projectlombok/lombok/1.18.42/lombok-1.18.42 \
    io/micronaut/micronaut-core/2.4.0/micronaut-core-2.4.0 \
    io/micronaut/data/micronaut-data-model/2.3.1/micronaut-data-model-2.3.1 \
    io/micronaut/micronaut-inject/2.4.0/micronaut-inject-2.4.0 \
    org/mvel/mvel2/2.4.0.Final/mvel2-2.4.0.Final; do
    jar=$jars/$(basename "$artifact").jar
    [[ -s $jar ]] || curl -fsSLo "$jar" "$central/$artifact.jar"
done
# MVEL 2.4.0 (the pinned version) needs java.lang.Compiler, removed in JDK 21: the oracle runs on JDK 17 (JAVA17_HOME).
export JAVA_HOME=${JAVA17_HOME:-/usr/lib/jvm/java-17-openjdk-amd64}
export PATH=$JAVA_HOME/bin:$PATH
cp=$(ls "$jars"/*.jar | tr "\n" ":")
rm -rf .scratch/oracle && mkdir -p .scratch/oracle
javac -nowarn -proc:full -cp "$cp" -processorpath "$jars/lombok-1.18.42.jar" -d .scratch/oracle $(find .scratch/src -name "*.java")
echo "$PWD/.scratch/oracle:$cp" > .scratch/oracle-classpath
