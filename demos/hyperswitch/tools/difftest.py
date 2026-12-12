#!/usr/bin/env python3
"""Differential runner: runs every case through the generated S++ scenario and compares it with the original's result.

  tools/difftest.py [--cases .scratch/cases.jsonl] [--expected .scratch/expected.jsonl] [--gen .scratch/gen] [--show N] [--timeout S]

cases.jsonl     one {"id", "scenario", "request": {...}} per line (the generated request JSON)
expected.jsonl  one {"id", "expect": {"path": value}} per line; path = dotted response path, array index as number;
                `@failure.code` addresses the rejection code reported by the S++ runtime (ExecutionTrace)
Numbers are compared as Decimal, everything else as text. Exit status 1 on any difference, timeout or missing result."""
import argparse, json, os, signal, subprocess
from decimal import Decimal

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument("--cases", default=os.path.join(root, ".scratch", "cases.jsonl"))
ap.add_argument("--expected", default=os.path.join(root, ".scratch", "expected.jsonl"))
ap.add_argument("--gen", default=os.environ.get("GEN", os.path.join(root, ".scratch", "gen")))
ap.add_argument("--domain", default="payments"); ap.add_argument("--models", default="demo.payments.payments.model"); ap.add_argument("--app", default="paymentsApp")
ap.add_argument("--show", type=int, default=8); ap.add_argument("--timeout", type=int, default=900)
a = ap.parse_args()
java = lambda n: os.path.join(os.environ["JAVA_HOME"], "bin", n)

def load(path):
    with open(path, encoding="utf-8") as f:
        return [(l.rstrip("\n"), json.loads(l, parse_float=Decimal)) for l in f if l.strip()]

def get(o, path):
    for k in path.split("."):
        if isinstance(o, list):
            try: o = o[int(k)]
            except (ValueError, IndexError): return None
        elif isinstance(o, dict): o = o.get(k)
        else: return None
        if o is None: return None
    return o

def same(x, y):
    try: return Decimal(str(x)) == Decimal(str(y))
    except Exception: return str(x) == str(y)

cp = open(os.path.join(a.gen, "classpath")).read().strip()
work = os.path.join(a.gen, "runner"); os.makedirs(work, exist_ok=True)
subprocess.run([java("javac"), "-nowarn", "-cp", cp, "-d", work, os.path.join(root, "tools", "runner", "SppJsonlRunner.java")], check=True)
cases = load(a.cases); expected = {r["id"]: r["expect"] for _, r in load(a.expected)}
p = subprocess.Popen([java("java"), "-cp", work + os.pathsep + cp, "SppJsonlRunner", a.domain, a.models, a.app],
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
try:
    out, err = p.communicate("\n".join(raw for raw, _ in cases) + "\n", timeout=a.timeout); timed_out = False
except subprocess.TimeoutExpired:
    os.killpg(p.pid, signal.SIGKILL); out, err = p.communicate(); timed_out = True
results = [json.loads(l[8:], parse_float=Decimal) for l in out.splitlines() if l.startswith("@RESULT ")]
diffs, bad = [], set()
for i, (_, c) in enumerate(cases):
    if i >= len(results):
        bad.add(c["id"]); diffs.append((c["id"], "<no result>", None, None)); continue
    for path, want in expected.get(c["id"], {}).items():
        got = get(results[i], path)
        if not same(got, want): bad.add(c["id"]); diffs.append((c["id"], path, want, got))
fields = sum(len(v) for v in expected.values())
print("cases %d  results %d  fields compared %d  differing cases %d  differing fields %d%s"
      % (len(cases), len(results), fields, len(bad), len(diffs), "  TIMEOUT" if timed_out else ""))
for d in diffs[:a.show]: print("DIFF %s %s expected %s got %s" % d)
if len(results) < len(cases) and not timed_out: print(err[-800:])
raise SystemExit(1 if diffs or timed_out else 0)
