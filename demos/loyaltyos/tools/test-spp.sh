#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .scratch
oracle/cases.py all --count 24 > .scratch/smoke.jsonl
tools/run-oracle.sh .scratch/smoke.jsonl .scratch/smoke-oracle.jsonl
tools/build-spp.sh
tools/difftest.py .scratch/smoke.jsonl .scratch/smoke-oracle.jsonl
python3 - <<'PY' >.scratch/bound.jsonl
import json
from pathlib import Path
cases = map(json.loads, Path(".scratch/smoke.jsonl").read_text().splitlines())
case = next(c for c in cases if c["unit"] == "redeem" and c["data"]["balanceBefore"] > 0)
case["data"]["requested"] = case["data"]["balanceBefore"]
print(json.dumps(case))
PY
tools/difftest.py --guard .scratch/bound.jsonl
