#!/bin/bash
# Run the native S++ functional tests of tests/spptest against the generated application. Needs JAVA_HOME (JDK 25), BASIC_CLI_JAR, Maven 3.9 on the PATH,
# and a Maven repository that holds the S++ Community SDK artifacts (SPP_M2, default ~/.m2/repository; mvn -Pbasic install of spp-basic).
# usage: tools/run-spptest.sh [spp test options]      e.g. --name cart-100
set -euo pipefail
cd "$(dirname "$0")/.."
export JAVA_HOME=${JAVA_HOME:?set JAVA_HOME to a JDK 25} PATH="$JAVA_HOME/bin:$PATH"
CLI=${BASIC_CLI_JAR:?set BASIC_CLI_JAR to the spp-basic-cli jar}
work=.scratch/spptest; rm -rf "$work"; mkdir -p "$work"
java -Djava.io.tmpdir=.scratch -jar "$CLI" generate --source spp --output "$work/project" --package demo.medusa --environment testing > "$work/generate.log"
python3 tools/stage_spptest.py "$work/project" tests/spptest
cd "$work/project"
MAVEN_ARGS="${SPP_M2:+-Dmaven.repo.local=$SPP_M2} ${MAVEN_ARGS:-}" java -Djdk.xml.maxGeneralEntitySizeLimit=67108864 -Djdk.xml.totalEntitySizeLimit=67108864 \
  -jar "$CLI" test --functional "$@"
