#!/usr/bin/env python3
"""Export a deterministic sample of the grid as native S++ functional tests (tests/spptest/*.spptest).
Each test sends the same request the difftest sends and expects every value the ORIGINAL Medusa returned for it.
usage: tools/export_spptest.py [STEP]    keep every STEP-th case of each kind (default 40); needs .scratch/cases.jsonl and .scratch/expected.jsonl"""
import json, os, re, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root)
step = int(sys.argv[1]) if len(sys.argv) > 1 else 40
ENUMS = {"taxMode", "kind", "type", "allocation", "budgetType"}
def lit(k, v, ind):
    if isinstance(v, bool): return "true" if v else "false"
    if isinstance(v, (int, float)): return str(v)
    if isinstance(v, str):
        if k in ENUMS or not re.fullmatch(r"-?\d+(\.\d+)?", v) or k in ("id", "currency", "target"): return json.dumps(v)
        return v
    if isinstance(v, dict): return obj(v, ind)
    if isinstance(v, list): return "[" + ", ".join(lit(k, x, ind) for x in v) + "]" if all(not isinstance(x, dict) for x in v) else "[" + ", ".join(obj(x, ind) for x in v) + "]"
    raise ValueError(v)
def obj(d, ind):
    pad = "    " * (ind + 1)
    return "{\n" + "".join("%s%s = %s;\n" % (pad, k, lit(k, v, ind + 1)) for k, v in d.items()) + "    " * ind + "}"
def path(p):
    out = "reply"
    for part in p.split("."):
        out += "[%s]" % part if part.isdigit() else ".size" if part == "length" else "." + part
    return out
cases = [json.loads(l) for l in open(".scratch/cases.jsonl")]
expected = {}
for l in open(".scratch/expected.jsonl"):
    r = json.loads(l); expected[r["id"]] = r["expect"]
by_kind = {}
for c in cases: by_kind.setdefault(c["scenario"], []).append(c)
os.makedirs("tests/spptest", exist_ok=True)
for scenario, rows in by_kind.items():
    out = ["domain medusa;", "application medusaApp;", ""]
    for c in rows[::step]:
        out.append('test "%s" scenario %s {' % (c["id"], scenario))
        out.append("    request {")
        for k, v in c["request"].items(): out.append("        %s = %s;" % (k, lit(k, v, 2)))
        out.append("    };")
        out.append("    expect accepted;")
        for p, want in expected[c["id"]].items():
            out.append("    expect %s == %s;" % (path(p), json.dumps(want) if isinstance(want, str) and not re.fullmatch(r"-?\d+(\.\d+)?", want) else want))
        out.append("}")
        out.append("")
    open("tests/spptest/%s.spptest" % scenario, "w").write("\n".join(out))
    print(scenario, len(rows[::step]), "tests")
