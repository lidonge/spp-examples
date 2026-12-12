#!/bin/bash
# Run the ORIGINAL Solidus classes on a case file: tools/run-oracle.sh cases/grid.jsonl expected/grid.jsonl
set -e
cd "$(dirname "$0")/.."
tools/fetch-upstream.sh; source tools/env.sh
$RUBY oracle/oracle.rb "$1" "$2"
