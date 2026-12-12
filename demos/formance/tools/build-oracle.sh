#!/bin/bash
# Build the oracle driver into the pinned numscript module with a go build overlay (the upstream tree is not modified apart from go.sum/go.mod resolution).
set -e
cd "$(dirname "$0")/.."; ROOT=$PWD
tools/fetch-upstream.sh; source tools/env.sh
cd $NS_SRC
mkdir -p $ROOT/.scratch
cat > $ROOT/.scratch/overlay.json <<J
{"Replace": {"$NS_SRC/internal/nsoracle/main.go": "$ROOT/oracle/driver/main.go"}}
J
GOFLAGS="-buildvcs=false -mod=mod" go build -overlay $ROOT/.scratch/overlay.json -o $ROOT/oracle/ns-oracle ./internal/nsoracle
