#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
for u in daycount schedule bond; do tools/difftest.py $u --count 128; done
