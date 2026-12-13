#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tools/difftest.py all --count 32
python3 tools/check-bounds.py
