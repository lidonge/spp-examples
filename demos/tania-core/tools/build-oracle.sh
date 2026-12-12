#!/usr/bin/env bash
# Fetch the pinned Tania and build the oracle driver (Go 1.23 or newer; GO_BIN names its bin directory if go is not on PATH).
set -euo pipefail
cd "$(dirname "$0")/.."
tools/fetch-upstream.sh
export PATH=${GO_BIN:+$GO_BIN:}$PATH GOFLAGS=-mod=mod
(cd .scratch/upstream && go build -o ../oracle-bin ./oracledriver)
