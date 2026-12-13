#!/usr/bin/env python3
"""Print the original's and the S++ result of one case: tools/probe.py UNIT INDEX."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import difftest as d

unit, index = sys.argv[1], int(sys.argv[2])
case = d.cases(unit)[index]
print(json.dumps(case))
print(d.run(["python3", "-I", "oracle/original.py"], [case])[0])
raw = d.run(["java", "-cp", (d.ROOT / ".scratch/spp/classpath").read_text().strip(), "SppRunner"],
            [{"scenario": d.SCENARIO[unit], "request": d.request(case)}], "@RESULT ")[0]
print(raw.get("_rejected") or raw["deal"])
