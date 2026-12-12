#!/bin/bash
# Clone exchange-core at the pinned commit and build it (JDK 25, Maven). No upstream source is committed here.
set -euo pipefail
cd "$(dirname "$0")/.."
PIN=400eacc95e322a39514efa302396a3f941328c0f
[ -d .scratch/upstream ] || git clone https://github.com/exchange-core/exchange-core .scratch/upstream
git -C .scratch/upstream checkout -q $PIN
(cd .scratch/upstream && mvn -q -DskipTests package dependency:copy-dependencies -DoutputDirectory=target/dependency)
