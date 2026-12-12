#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tools/difftest.py all --count 40
tools/difftest.py inventory --stale-check
tools/difftest.py folio --folio-bound-check
