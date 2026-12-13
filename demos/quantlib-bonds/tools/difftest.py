#!/usr/bin/env python3
"""Run QuantLib and the generated S++ scenarios on the same cases and compare day counts, schedules and bonds."""
import argparse
from decimal import Decimal
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "oracle"))
from cases import COUNT, cases

SCENARIO = {"daycount": "yearFraction", "schedule": "makeSchedule", "bond": "priceBond"}
FRACTION = Decimal("1e-12")   # QuantLib computes in double precision, the S++ in decimal
AMOUNT = Decimal("1e-9")


def run(command, rows, prefix=""):
    payload = "".join(json.dumps(row) + "\n" for row in rows)
    process = subprocess.run(command, cwd=ROOT, input=payload, capture_output=True, text=True, timeout=600)
    if process.returncode:
        raise RuntimeError(f"{command[0]} failed ({process.returncode})\n{process.stderr[-6000:]}")
    records = [json.loads(line[len(prefix):], parse_float=Decimal) for line in process.stdout.splitlines()
               if line.startswith(prefix)]
    if len(records) != len(rows):
        raise RuntimeError(f"{command[0]} returned {len(records)} records for {len(rows)} inputs")
    return records


def request(case):
    deal = {"counter": case.get("counter"), "termination": case["termination"]}
    if case["unit"] == "daycount":
        deal.update(fromDay=case["from"], toDay=case["to"])
    else:
        deal.update(weekends=case["calendar"] == "weekends", holidays=[{"day": d} for d in case["holidays"]],
                    effective=case["effective"], months=case["months"], convention=case["convention"],
                    terminationConvention=case["terminationConvention"], rule=case["rule"], endOfMonth=case["endOfMonth"],
                    first=case["first"], nextToLast=case["nextToLast"], dates=[], raw=[], reverse=[], adjusted=[], kept=[])
    if case["unit"] == "bond":
        deal.update(rate=str(case["rate"]), paymentConvention=case["paymentConvention"], settlement=case["settlement"],
                    coupons=[])
    return {"deal": deal}


def project(case, output):
    """The S++ result in the shape of the original's, numbers as Decimal."""
    if "_rejected" in output:
        return {"error": True}
    deal = output["deal"]
    if case["unit"] == "daycount":
        return {"days": deal["days"], "fraction": Decimal(str(deal["fraction"]))}
    dates = [d["day"] for d in deal.get("dates") or []]
    if case["unit"] == "schedule":
        return {"dates": dates}
    coupons = [{"start": c["start"], "end": c["end"], "payment": c["payment"], "amount": Decimal(str(c["amount"]))}
               for c in deal.get("coupons") or []]
    return {"coupons": coupons, "redemption": {"date": deal["redemption"], "amount": Decimal(100)},
            "accrued": Decimal(str(deal["accrued"]))}


def expected(case, original):
    if "error" in original:
        return original
    if case["unit"] == "daycount":
        return {"days": original["days"], "fraction": Decimal(original["fraction"])}
    if case["unit"] == "bond":
        return {"coupons": [{**c, "amount": Decimal(c["amount"])} for c in original["coupons"]],
                "redemption": {"date": original["redemption"]["date"], "amount": Decimal(original["redemption"]["amount"])},
                "accrued": Decimal(original["accrued"])}
    return original


def tolerance(path):
    return FRACTION if path.endswith("fraction") else AMOUNT


def compare(wanted, got, path=""):
    if isinstance(wanted, dict) and isinstance(got, dict) and wanted.keys() == got.keys():
        for key in wanted:
            yield from compare(wanted[key], got[key], f"{path}.{key}")
    elif isinstance(wanted, list) and isinstance(got, list) and len(wanted) == len(got):
        for index, (a, b) in enumerate(zip(wanted, got, strict=True)):
            yield from compare(a, b, f"{path}[{index}]")
    elif isinstance(wanted, Decimal) and isinstance(got, Decimal):
        yield path, wanted, got if abs(wanted - got) > tolerance(path) else wanted
    else:
        yield path, wanted, got


def difftest(unit, build, count):
    grid = cases(unit, count)
    original = run([os.environ.get("ORACLE_PYTHON", "python3"), "-I", "oracle/original.py"], grid)
    requests = [{"scenario": SCENARIO[unit], "request": request(case)} for case in grid]
    generated = run(["java", "-cp", (build / "classpath").read_text().strip(), "SppRunner"], requests, "@RESULT ")
    fields = differences = errors = 0
    for index, (case, wanted, raw) in enumerate(zip(grid, original, generated, strict=True)):
        got = project(case, raw)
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
            print(f"{unit}: S++ did not terminate within 600 s")
            return 2
        except RuntimeError as error:
            if "java failed" not in str(error):
                raise
            print(f"{unit}: S++ crashed: {str(error).splitlines()[-1][:120]}")
            return 2
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
