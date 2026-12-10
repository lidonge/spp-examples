#!/usr/bin/env python3
"""Generic differential runner for a generated read-only S++ scenario.
  difftest.py --cases cases.jsonl --expected expected.jsonl [--domain billing --models demo.ledger.ledger.model] [--classpath FILE] [--report out.json]
cases.jsonl     one {"id", "scenario", "request": {...}} per line (request = the generated request JSON)
expected.jsonl  one {"id", "expect": {"path": value, ...}} per line; path = dotted response path, array index as number (rows.0.principal)
Numbers compare as Decimal, everything else as text. Prints counts and the first differences; exit 1 on any difference.
The expected side comes from the original program (oracle); app specific adapters write both files (see fineract_cases.py)."""
import argparse, json, subprocess, sys, os
from decimal import Decimal
ap = argparse.ArgumentParser()
ap.add_argument("--cases", required=True); ap.add_argument("--expected", required=True)
ap.add_argument("--domain", default="bom"); ap.add_argument("--models", default="demo.bom.bom.model"); ap.add_argument("--app", default="bomApp"); ap.add_argument("--classified", help="file with ids of cases whose expected outcome is a classified departure (original crashes); reported apart")
ap.add_argument("--classpath", default=".scratch/gen/classpath"); ap.add_argument("--dump"); ap.add_argument("--report"); ap.add_argument("--show", type=int, default=8)
a = ap.parse_args()
cases = [json.loads(l) for l in open(a.cases) if l.strip()]
expected = {}
for l in open(a.expected):
    if l.strip():
        r = json.loads(l); expected[r["id"]] = r["expect"]
cp = open(a.classpath).read().strip()
p = subprocess.run([os.path.join(os.environ["JAVA_HOME"], "bin", "java"), "-cp", cp, "SppRunner", a.domain, a.models, a.app],
                   input="\n".join(json.dumps({"scenario": c["scenario"], "request": c["request"]}) for c in cases), capture_output=True, text=True)
results = [json.loads(l[8:], parse_float=Decimal) for l in p.stdout.splitlines() if l.startswith("@RESULT ")]
if a.dump: open(a.dump, "w").write("\n".join(json.dumps(r) for r in results) + "\n")
def get(o, path):
    for k in path.split("."):
        o = (o[int(k)] if int(k) < len(o) else None) if isinstance(o, list) else o.get(k) if isinstance(o, dict) else None
        if o is None: return None
    return o
def same(x, y):
    try: return Decimal(str(x)) == Decimal(str(y))
    except Exception: return str(x) == str(y)
diffs, bad_cases = [], set()
for i, c in enumerate(cases):
    if i >= len(results):
        bad_cases.add(c["id"]); diffs.append((c["id"], "<no result>", None, None)); continue
    for path, want in expected.get(c["id"], {}).items():
        got = get(results[i], path)
        if not same(got, want): bad_cases.add(c["id"]); diffs.append((c["id"], path, want, got))
fields = sum(len(v) for v in expected.values())
classified = set(l.strip() for l in open(a.classified)) if a.classified else set()
print("cases %d  results %d  fields compared %d  differing cases %d  differing fields %d" % (len(cases), len(results), fields, len(bad_cases), len(diffs)))
ncl = len([c for c in cases if c["id"] in classified]); nclbad = len([i for i in bad_cases if i in classified])
print("exact cases %d (differ %d)  classified departures %d (differ %d)" % (len(cases) - ncl, len(bad_cases) - nclbad, ncl, nclbad))
for d in diffs[:a.show]: print("DIFF %s %s expected %s got %s" % d)
if len(results) < len(cases): print(p.stderr[-800:])
if a.report: json.dump({"cases": len(cases), "differing_cases": sorted(bad_cases), "diffs": diffs[:500]}, open(a.report, "w"))
sys.exit(1 if diffs else 0)
