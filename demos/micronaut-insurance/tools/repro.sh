#!/usr/bin/env bash
# Build repro/null-collection and run its two requests (needs BASIC_CLI_JAR, SDK_M2, JDK 25).
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .scratch/gap/tools
sed "s/insurance/gap/g; s/demo.insure/demo.gap/" tools/SppRunner.java > .scratch/gap/tools/SppRunner.java
SPP_PACKAGE=demo.gap SPP_RUNNER=$PWD/.scratch/gap/tools/SppRunner.java tools/build-spp.sh repro/null-collection "$PWD/.scratch/gap/spp"
for request in '{"scenario":"sumUp","request":{"bag":{}}}' '{"scenario":"sumUp","request":{"bag":{"marks":[1.50]}}}'; do
    echo "$request"
    echo "$request" | java -cp "$(cat .scratch/gap/spp/classpath)" SppRunner 2>&1 | grep -E "NullPointerException|@RESULT" || true
done
