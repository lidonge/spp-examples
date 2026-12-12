#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
unit=${1:?usage: test-spp.sh UNIT}
tools/difftest.py "$unit" --count 24
