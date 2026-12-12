#!/bin/bash
# tools/run-oracle.sh cases/grid.jsonl expected/grid.jsonl
cd "$(dirname "$0")/.."; source tools/env.sh
oracle/ns-oracle "$1" "$2"
