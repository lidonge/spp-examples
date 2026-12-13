#!/usr/bin/env python3
"""Check both journal positions after a lower- and upper-bound rejection."""

import json
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[1]
base = dict(unit="transfer", amount=5, transferOut=True, hasInventory=True, depot=True,
            otherHasInventory=True, samePosition=False, duplicateTime=False,
            assertCode="QUANTUM_BOUND_REJECTED")
cases = [
    dict(base, primary=3, other=10, reportedPrimary=10),
    dict(base, primary=10, other=2_147_483_647),
    dict(base, primary=10, other=3, transferOut=False),
]
result = subprocess.run([str(root / "tools/run-spp.sh")], cwd=root, check=True, text=True,
                        input="".join(json.dumps(case) + "\n" for case in cases), stdout=subprocess.PIPE)
actual = [json.loads(line[8:]) for line in result.stdout.splitlines() if line.startswith("@RESULT ")]
expected = [dict(accepted=False, primary=case["primary"], other=case["other"],
                 primaryDelta=0, otherDelta=0) for case in cases]
if actual != expected:
    raise SystemExit(f"Unexpected balance after rejection: {actual!r}")
print("bounds: 3 rejected transfers, both journal balances preserved")
