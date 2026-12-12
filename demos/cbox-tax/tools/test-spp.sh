#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
for unit in split supply invoice; do
    tools/difftest.py "$unit" --count 128
done
