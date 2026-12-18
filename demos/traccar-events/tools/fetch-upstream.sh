#!/usr/bin/env bash
# Clone Traccar at the pinned commit, compile its session-state processors and the model they use, and
# compile the oracle driver. Traccar needs Gradle for a full build; the processors only need the few model
# classes below, so javac runs with the whole source path and keeps the classes it can generate
# (netty-dependent protocol classes elsewhere in the tree are never loaded).
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD
scratch=$root/.scratch
upstream=$scratch/upstream
commit=5b477ef83aa1951eedfb47b47701ae116f7ad59a
mkdir -p "$scratch/jars"
if [[ ! -d "$upstream/.git" ]]; then
    git clone --depth 1 https://github.com/traccar/traccar.git "$upstream"
fi
if [[ $(git -C "$upstream" rev-parse HEAD) != "$commit" ]]; then
    git -C "$upstream" fetch --quiet --depth 1 origin "$commit"
    git -C "$upstream" checkout --quiet "$commit"
fi
[[ $(git -C "$upstream" rev-parse HEAD) == "$commit" ]]
grep -q "Apache License" "$upstream/LICENSE.txt"
cmp "$root/oracle/UPSTREAM-LICENSE" "$upstream/LICENSE.txt"
central=https://repo1.maven.org/maven2
for artifact in \
    com/fasterxml/jackson/core/jackson-annotations/2.18.3/jackson-annotations-2.18.3 \
    com/fasterxml/jackson/core/jackson-core/2.18.3/jackson-core-2.18.3 \
    com/fasterxml/jackson/core/jackson-databind/2.18.3/jackson-databind-2.18.3 \
    com/google/guava/guava/33.4.0-jre/guava-33.4.0-jre \
    com/google/inject/guice/4.2.2/guice-4.2.2 \
    com/google/inject/extensions/guice-servlet/4.2.2/guice-servlet-4.2.2 \
    org/slf4j/slf4j-api/2.0.9/slf4j-api-2.0.9 \
    jakarta/inject/jakarta.inject-api/2.0.1/jakarta.inject-api-2.0.1 \
    jakarta/annotation/jakarta.annotation-api/2.1.1/jakarta.annotation-api-2.1.1 \
    org/apache/commons/commons-lang3/3.17.0/commons-lang3-3.17.0 \
    commons-codec/commons-codec/1.17.1/commons-codec-1.17.1 \
    org/locationtech/spatial4j/spatial4j/0.8/spatial4j-0.8 \
    org/locationtech/jts/jts-core/1.19.0/jts-core-1.19.0 \
    org/mnode/ical4j/ical4j/4.5.0/ical4j-4.5.0; do
    jar=$scratch/jars/$(basename "$artifact").jar
    [[ -s $jar ]] || curl -fsSLo "$jar" "$central/$artifact.jar"
done
cp=$(ls "$scratch"/jars/*.jar | paste -sd:)
rm -rf "$scratch/classes"
mkdir -p "$scratch/classes"
# Errors are expected for classes this slice never loads; keep every class that compiled.
javac -nowarn -proc:none -XDshould-stop.ifError=GENERATE -XDshould-stop.at=GENERATE -Xmaxerrs 1 \
    -cp "$cp" -sourcepath "$upstream/src/main/java" -d "$scratch/classes" \
    "$upstream"/src/main/java/org/traccar/session/state/{MotionProcessor,OverspeedProcessor}.java >/dev/null 2>&1 || true
javac -nowarn -cp "$scratch/classes:$cp" -d "$scratch/classes" oracle/Oracle.java
echo "$scratch/classes:$cp" > "$scratch/oracle-classpath"
