#!/usr/bin/env python3
"""Run the original tariff-core functions and the generated S++ scenarios on the same cases."""
import argparse
from decimal import ROUND_HALF_EVEN, Decimal
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "oracle"))
from cases import COUNT, cases

SCENARIO = {"blocks": "allocate", "key": "blockPeriodKey", "select": "selectComponent"}
TWELVE = Decimal("1e-12")


def run(command, rows, prefix=""):
    payload = "".join(json.dumps(row) + "\n" for row in rows)
    process = subprocess.run(command, cwd=ROOT, input=payload, capture_output=True, text=True, timeout=300)
    if process.returncode:
        raise RuntimeError(f"{command[0]} failed ({process.returncode})\n{process.stderr[-6000:]}")
    records = [json.loads(line[len(prefix):], parse_float=Decimal) for line in process.stdout.splitlines()
               if line.startswith(prefix)]
    if len(records) != len(rows):
        raise RuntimeError(f"{command[0]} returned {len(records)} records for {len(rows)} inputs")
    return records


def seconds(text):
    parts = [int(p) for p in text.split(":")]
    return parts[0] * 3600 + parts[1] * 60 + (parts[2] if len(parts) > 2 else 0)


def request(case):
    unit = case["unit"]
    if unit == "blocks":
        return {"allocation": {
            "period": case["period"].upper(), "prorate": case["prorate"], "quantity": case["quantity"], "used": case["used"],
            "periodDays": case["periodDays"],
            "tiers": [{"rate": t["rate"], "open": t["upTo"] is None, "upTo": t["upTo"] or "0"} for t in case["tiers"]]}}
    if unit == "key":
        return {"blockKey": {"period": case["period"].upper(), "day": case["day"], "billingStart": case["billingStart"]}}
    components, windows = [], []
    for number, c in enumerate(case["components"]):
        row = {"no": number, "kind": c["kind"].upper()}
        if c["kind"] != "usage":
            row.update(register=c["register"].upper(), direction="IMPORT", priced=True, rate=c["rate"])
        else:
            source = c["source"]
            row.update(register=c["register"].upper(), direction=c["direction"].upper(), stack=c["stack"], season=c["season"],
                       timed=c["windows"] is not None, priced=c["rate"] is not None, rate=c["rate"] or "0",
                       blocked=c["blocks"] is not None, blockRate=c["blocks"] or "0")
            if source:
                row.update(entity=source["entity"], multiplier=source["multiplier"], adder=source["adder"],
                           unitScale=source["unitScale"])
            for w in c["windows"] or []:
                windows.append({"owner": number, "days": [d + 1 for d in w["days"]], "start": seconds(w["start"]),
                                "end": seconds(w["end"])})
        components.append(row)
    resolved = [{"entity": k, "value": v} for k, v in (case["resolved"] or {}).items()]
    seasons = [{"name": s["name"], "first": int(s["from"].replace("-", "")), "last": int(s["to"].replace("-", ""))}
               for s in case["seasons"]]
    return {"lookup": {"seasons": seasons, "treatment": case["treatment"].upper(), "components": components,
                       "windows": windows, "resolved": resolved, "holidays": [{"day": d} for d in case["holidays"]],
                       "day": case["day"], "secs": seconds(case["time"]), "register": case["register"].upper(),
                       "direction": case["direction"].upper()}}


def prorated(case):
    return case["prorate"] and case["period"] in ("month", "quarter", "year")


def project(case, output):
    """The S++ result in the shape of the original's, with numbers as Decimal."""
    if "_rejected" in output:
        return {"error": True}
    unit = case["unit"]
    if unit == "blocks":
        charges = output["allocation"].get("charges") or []
        return {"charges": [{"tier": c["tier"], "quantity": Decimal(str(c["quantity"])), "rate": Decimal(str(c["rate"]))}
                            for c in charges]}
    if unit == "key":
        return {"key": output["blockKey"]["parts"]}
    lookup = output["lookup"]
    result = {"season": lookup.get("season"), "found": bool(lookup.get("found"))}
    if result["found"]:
        result.update(index=lookup["index"], rate=Decimal(str(lookup["rate"])) if lookup.get("priced") else None)
    return result


def expected(case, original):
    """The original's result with decimal text as Decimal; prorated quantities rounded to 12 places."""
    if case["unit"] == "blocks" and "charges" in original:
        digits = TWELVE if prorated(case) else None
        def number(text):
            value = Decimal(text)
            return value.quantize(digits, ROUND_HALF_EVEN) if digits else value
        return {"charges": [{"tier": c["tier"], "quantity": number(c["quantity"]), "rate": Decimal(c["rate"])}
                            for c in original["charges"]]}
    if case["unit"] == "select" and original.get("rate") is not None:
        return {**original, "rate": Decimal(original["rate"])}
    return original


def compare(wanted, got, path=""):
    if isinstance(wanted, dict) and isinstance(got, dict) and wanted.keys() == got.keys():
        for key in wanted:
            yield from compare(wanted[key], got[key], f"{path}.{key}")
    elif isinstance(wanted, list) and isinstance(got, list) and len(wanted) == len(got):
        for index, (a, b) in enumerate(zip(wanted, got, strict=True)):
            yield from compare(a, b, f"{path}[{index}]")
    else:
        yield path, wanted, got


def difftest(unit, build, count):
    grid = list(cases(unit, count))
    original = run([os.environ.get("ORACLE_PYTHON", "python3.12"), "-I", "oracle/original.py"], grid)
    requests = [{"scenario": SCENARIO[unit], "request": request(case)} for case in grid]
    generated = run(["java", "-cp", (build / "classpath").read_text().strip(), "SppRunner"], requests, "@RESULT ")
    fields = differences = errors = 0
    for index, (case, wanted, raw) in enumerate(zip(grid, original, generated, strict=True)):
        got = project(case, raw)
        if unit == "blocks" and "charges" in got and prorated(case):
            for charge in got["charges"]:
                charge["quantity"] = charge["quantity"].quantize(TWELVE, ROUND_HALF_EVEN)
        errors += "error" in wanted
        for path, a, b in compare(expected(case, wanted), got):
            fields += 1
            if a != b:
                if differences < 4:
                    print(f"{unit} case {index} {path}: original={a!r}, S++={b!r}")
                differences += 1
    print(f"{unit}: {len(grid)} cases ({errors} rejected), {fields} fields, {differences} differences")
    return differences == 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("unit", nargs="?", choices=SCENARIO)
    parser.add_argument("--build", type=Path, default=ROOT / ".scratch/spp")
    parser.add_argument("--count", type=int, default=COUNT)
    args = parser.parse_args()
    passed = True
    for unit in [args.unit] if args.unit else SCENARIO:
        try:
            passed = difftest(unit, args.build, args.count) and passed
        except subprocess.TimeoutExpired:
            print(f"{unit}: S++ did not terminate within 300 s")
            return 2
        except RuntimeError as error:
            if "java failed" not in str(error) and "rejected a fixture" not in str(error):
                raise
            print(f"{unit}: S++ crashed: {str(error).splitlines()[-1][:120]}")
            return 2
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
