#!/usr/bin/env python3
"""Run the original ASC Lab domain classes and the generated S++ scenarios on the same cases."""
import os
import argparse
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "oracle"))
from cases import COUNT, UNITS, cases

ORACLE_JAVA = os.environ.get("JAVA17_HOME", "/usr/lib/jvm/java-17-openjdk-amd64") + "/bin/java"


def run(command, rows, prefix=""):
    payload = "".join(json.dumps(row) + "\n" for row in rows)
    process = subprocess.run(command, cwd=ROOT, input=payload, capture_output=True, text=True, timeout=300)
    if process.returncode:
        raise RuntimeError(f"{command[0]} failed ({process.returncode})\n{process.stderr[-6000:]}")
    return [json.loads(line[len(prefix):], parse_float=Decimal)
            for line in process.stdout.splitlines() if line.startswith(prefix)]


def number(value):
    return None if value is None else Decimal(str(value))


def requests(case):
    """The same case as S++ requests: (scenario, request) pairs, one per observation."""
    unit = case["unit"]
    if unit == "price":
        a = case["answers"]
        quote = {"product": case["product"], "adults": a.get("NUM_OF_ADULTS", 0), "children": a.get("NUM_OF_CHILDREN", 0),
                 "destination": a.get("DESTINATION", "EUR") if a.get("DESTINATION", "EUR") in ("EUR", "WORLD") else "OTHER",
                 "area": a.get("AREA", 0), "housing": a.get("TYP", "APT") if a.get("TYP", "APT") in ("APT", "HOUSE") else "OTHER",
                 "flood": a.get("FLOOD") == "YES", "claims": a.get("NUM_OF_CLAIM", 0),
                 "covers": [{"code": c} for c in case["covers"]], "markups": []}
        return [("quotePremium", {"quote": quote})]
    if unit == "balance":
        kind = {"expected": "EXPECTED", "in": "RECEIVED", "out": "RELEASED"}
        entries = [{"kind": kind[e["kind"]], "amount": e["amount"], "date": e["date"]} for e in case["entries"]]
        return [("balanceOn", {"statement": {"at": at, "entries": entries}}) for at in case["at"]]
    if unit == "expired":
        return [("offerExpiry", {"offerAge": {"created": case["created"], "at": case["at"]}})]
    return None


def project(case, outputs):
    unit = case["unit"]
    if unit == "price":
        quote = outputs[0]["quote"]
        return {"total": number(quote["total"]),
                "covers": {c["code"]: number(c["price"]) if c.get("priced") else None for c in quote["covers"]}}
    if unit == "balance":
        return {"balances": [number(o["statement"]["balance"]) for o in outputs]}
    return {"expired": outputs[0]["offerAge"]["expired"]}


def normalise_original(case, row):
    unit = case["unit"]
    if unit == "price" and "crash" not in row:
        return {"total": number(row["total"]), "covers": {k: number(v) for k, v in row["covers"].items()}}
    if unit == "balance":
        return {"balances": [number(b) for b in row["balances"]]}
    if unit == "terminate":
        return {"steps": [{"error": s["error"], "versions": [dict(v, total=number(v["total"]),
                covers={k: number(x) for k, x in v["covers"].items()}) for v in s["versions"]]} for s in row["steps"]]}
    return row


def terminate_sequence(case, scenario_runner):
    """Replay the terminations step by step, feeding each accepted version list back in."""
    prices = {code: Decimal(price) for code, price in case["covers"].items()}
    versions = [{"number": 1, "coverFrom": case["from"], "coverTo": case["to"], "validFrom": case["from"],
                 "validTo": case["to"], "total": sum(prices.values()), "lines": [{"code": c, "price": p} for c, p in sorted(prices.items())]}]
    steps = []
    for at in case["terminations"]:
        output = scenario_runner("terminatePolicy", {"termination": {"at": at, "versions": versions}})
        error = output.get("_rejected")
        if error is None:
            versions = output["termination"]["versions"]
        steps.append({"error": error, "versions": [
            {"number": v["number"], "coverFrom": v["coverFrom"], "coverTo": v["coverTo"], "validFrom": v["validFrom"],
             "validTo": v["validTo"], "total": number(v["total"]),
             "covers": {l["code"]: number(l["price"]) for l in v["lines"]}} for v in versions]})
    return {"steps": steps}


class Sepp:
    def __init__(self, build):
        classpath = (build / "classpath").read_text().strip()
        self.process = subprocess.Popen(["java", "-cp", classpath, "SppRunner"], cwd=ROOT, text=True,
                                        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=open(ROOT / ".scratch/runner.err", "w"))

    def call(self, scenario, request):
        self.process.stdin.write(json.dumps({"scenario": scenario, "request": request}, default=str) + "\n")
        self.process.stdin.flush()
        while True:
            line = self.process.stdout.readline()
            if not line:
                raise RuntimeError("java failed: S++ runner stopped")
            if line.startswith("@RESULT "):
                return json.loads(line[8:], parse_float=Decimal)

    def close(self):
        self.process.stdin.close()
        self.process.wait()


def compare(expected, actual, path=""):
    if isinstance(expected, dict) and isinstance(actual, dict) and expected.keys() == actual.keys():
        for key in expected:
            yield from compare(expected[key], actual[key], f"{path}.{key}")
    elif isinstance(expected, list) and isinstance(actual, list) and len(expected) == len(actual):
        for index, (wanted, got) in enumerate(zip(expected, actual, strict=True)):
            yield from compare(wanted, got, f"{path}[{index}]")
    else:
        yield path, expected, actual


def difftest(unit, build, count):
    grid = list(cases(unit, count))
    original = run([ORACLE_JAVA, "-cp", (ROOT / ".scratch/oracle-classpath").read_text().strip(), "OracleMain"], grid)
    sepp = Sepp(build)
    fields = differences = departures = 0
    try:
        for index, (case, row) in enumerate(zip(grid, original, strict=True)):
            if unit == "terminate":
                got = terminate_sequence(case, sepp.call)
            else:
                got = project(case, [sepp.call(s, r) for s, r in requests(case)])
            if "crash" in row:        # the original throws a NullPointerException: classified, not compared
                departures += 1
                if any(o is None for o in got["covers"].values()) is False:
                    raise RuntimeError(f"unpriced cover expected in crash case {index}")
                continue
            for path, wanted, actual in compare(normalise_original(case, row), got):
                fields += 1
                if wanted != actual:
                    if differences < 4:
                        print(f"{unit} case {index} {path}: original={wanted!r}, S++={actual!r}; input={json.dumps(case)}")
                    differences += 1
    finally:
        sepp.close()
    note = f", {departures} classified original crashes" if departures else ""
    print(f"{unit}: {len(grid)} cases, {fields} compared fields, {differences} differences{note}")
    return differences == 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("unit", nargs="?", choices=UNITS)
    parser.add_argument("--build", type=Path, default=ROOT / ".scratch/spp")
    parser.add_argument("--count", type=int, default=COUNT)
    args = parser.parse_args()
    passed = True
    for unit in [args.unit] if args.unit else UNITS:
        try:
            passed = difftest(unit, args.build, args.count) and passed
        except RuntimeError as error:
            if "java failed" not in str(error):
                raise
            print(f"{unit}: S++ crashed")
            return 2
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
