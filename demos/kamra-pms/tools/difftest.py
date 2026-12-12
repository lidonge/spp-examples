#!/usr/bin/env python3
"""Compare named fields from pinned Kamra and generated S++."""

import argparse
from decimal import Decimal
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "oracle"))
from cases import UNITS, generate

CANCELLATION_FIELDS = ("daysBefore", "insideWindow", "appliedBasis", "hasTier", "tierDays", "chargePercent", "fee")
FOLIO_FIELDS = ("chargesTotal", "taxTotal", "adjustment", "grandTotal", "paymentsTotal")


def select(row, fields):
    return {field: row[field] for field in fields}


def project(unit, row):
    if "runtimeError" in row:
        return {"runtimeError": row["runtimeError"]}
    if unit == "inventory":
        return dict(**select(row["stay"], ("sellable", "accepted")),
                    nights=[select(p, ("night", "left", "free", "committed")) for p in row["roomNights"]])
    if unit == "pricing":
        quote = row["quote"]
        return dict(nightCount=len(quote["nights"]), roomTotal=quote["roomTotal"],
                    nights=[select(n, ("night", "rate")) for n in quote["nights"]])
    if unit == "cancellation":
        return select(row["cancel"], CANCELLATION_FIELDS)
    return dict(**select(row["folio"], FOLIO_FIELDS), balance=row["balance"],
                charges=[select(c, ("tax", "total")) for c in row["folio"]["charges"]],
                chargePosted=row["chargePosted"], paymentPosted=row["paymentPosted"])


def parse_rows(text, prefix=""):
    return [json.loads(line[len(prefix):], parse_float=Decimal)
            for line in text.splitlines() if line.startswith(prefix)]


def run_spp(unit, payload, build_dir):
    classpath = (build_dir / "classpath").read_text().strip()
    result = subprocess.run(
        ["java", "-XX:ActiveProcessorCount=2", f"-Djava.io.tmpdir={build_dir / 'tmp'}",
         "-cp", classpath, "SppRunner", unit],
        input=payload, text=True, capture_output=True, cwd=build_dir,
    )
    if result.returncode:
        print(result.stderr[-6000:], file=sys.stderr)
        print(result.stdout[-2000:], file=sys.stderr)
        result.check_returncode()
    return parse_rows(result.stdout, "@RESULT ")


def payload(cases):
    return "".join(json.dumps(case, separators=(",", ":")) + "\n" for case in cases)


def compare(unit, count, seed, build_dir):
    inputs = list(generate(unit, count, seed))
    count = len(inputs)
    lines = payload(inputs)
    original = subprocess.run(
        [sys.executable, str(ROOT / "oracle/original.py"), unit],
        input=lines, text=True, stdout=subprocess.PIPE, check=True,
    )
    expected = parse_rows(original.stdout)
    actual = run_spp(unit, lines, build_dir)
    if len(expected) != count or len(actual) != count:
        raise AssertionError(f"{unit}: expected {count} rows, original={len(expected)}, S++={len(actual)}")
    fields = differing_cases = differing_fields = 0
    examples, departures = [], []
    for index, (want, row) in enumerate(zip(expected, actual)):
        if unit == "cancellation":
            # Classified departure D1: the original rounds a float product; the reference is the exact decimal fee.
            exact = Decimal(want.pop("exactFee"))
            if want["fee"] != exact:
                tier = inputs[index]["tiers"]
                departures.append(dict(index=index, subtotal=inputs[index]["subtotal"], tiers=tier,
                                       original=want["fee"], exact=exact, spp=row.get("cancel", {}).get("fee")))
                want["fee"] = exact
        if unit == "folio":
            want.update(chargePosted=want["grandTotal"], paymentPosted=want["paymentsTotal"])
        want_flat = dict(flatten(want))
        got_flat = dict(flatten(project(unit, row)))
        paths = sorted(want_flat.keys() | got_flat.keys())
        diffs = {path: [want_flat.get(path, "<missing>"), got_flat.get(path, "<missing>")]
                 for path in paths if want_flat.get(path, "<missing>") != got_flat.get(path, "<missing>")}
        fields += len(paths)
        if diffs:
            differing_cases += 1
            differing_fields += len(diffs)
            if len(examples) < 3:
                examples.append(dict(index=index, input=inputs[index], fields=diffs))
    return dict(unit=unit, cases=count, compared_fields=fields, differing_cases=differing_cases,
                differing_fields=differing_fields, examples=examples, departures=departures)


def flatten(value, path=""):
    if isinstance(value, dict):
        for key, child in value.items():
            yield from flatten(child, f"{path}.{key}" if path else key)
    elif isinstance(value, list):
        yield f"{path}.length", len(value)
        for index, child in enumerate(value):
            yield from flatten(child, f"{path}[{index}]")
    else:
        yield path, value


def stale_inventory(build_dir):
    case = dict(stay=dict(physicalFree=1, requested=1, existing=[]), staleNight=1,
                roomNights=[dict(night=day, capacity=1, groupHeld=0)
                            for day in ("2027-01-13", "2027-01-14")])
    rows = run_spp("inventory", payload([case]), build_dir)
    assert len(rows) == 1, rows
    row = rows[0]
    state = [(p["left"], p["free"], p["committed"]) for p in row["roomNights"]]
    assert row["stay"]["accepted"] and row.get("runtimeError") == "QUANTUM_BOUND_REJECTED", row
    assert state == [(1, 1, 0), (1, 0, 1)], state
    print("Stale inventory: rejected the whole two-night request and preserved both journal positions.")


def folio_bound(build_dir):
    case = dict(closed=False, roundTotal=False, savedAdjustment="0.00", payments=[],
                charges=[dict(amount="1000000.01", taxRate="0.00")])
    rows = run_spp("folio", payload([case]), build_dir)
    assert len(rows) == 1, rows
    row = rows[0]
    assert row.get("runtimeError") == "QUANTUM_BOUND_REJECTED", row
    assert (row["balance"], row["chargePosted"], row["paymentPosted"]) == (0, 0, 0), row
    print("Folio bound: rejected an out-of-range posting and preserved all monetary positions.")


def default_build():
    return Path(os.environ.get("BUILD_DIR", ROOT / ".scratch/build")).resolve()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("unit", choices=(*UNITS, "all"))
    parser.add_argument("--count", type=int, default=1200, help="seeded cases per unit, plus fixed regressions")
    parser.add_argument("--seed", type=int, default=2809)
    parser.add_argument("--build-dir", type=Path, default=default_build())
    parser.add_argument("--report", type=Path)
    parser.add_argument("--stale-check", action="store_true")
    parser.add_argument("--folio-bound-check", action="store_true")
    args = parser.parse_args()
    if args.count < 1:
        parser.error("--count must be positive")
    if args.stale_check:
        stale_inventory(args.build_dir.resolve())
        return 0
    if args.folio_bound_check:
        folio_bound(args.build_dir.resolve())
        return 0
    reports = []
    for unit in UNITS if args.unit == "all" else (args.unit,):
        report = compare(unit, args.count, args.seed, args.build_dir.resolve())
        reports.append(report)
        print(f"{unit}: {report['cases']} cases, {report['compared_fields']} fields, "
              f"{report['differing_cases']} differing cases, {report['differing_fields']} differing fields", flush=True)
        for dep in report["departures"]:
            print(f"  classified departure D1 case {dep['index']}: subtotal {dep['subtotal']}, tiers {dep['tiers']}: "
                  f"original {dep['original']}, exact decimal {dep['exact']}, S++ {dep['spp']}", flush=True)
        if report["departures"]:
            print(f"  {len(report['departures'])} cancellation fees classified as D1 (S++ equals the exact decimal in every one)", flush=True)
        for example in report["examples"]:
            print(json.dumps(example, default=str), file=sys.stderr)
    if args.report:
        args.report.write_text(json.dumps(reports, indent=2, default=str) + "\n")
    return int(any(report["differing_cases"] for report in reports))


if __name__ == "__main__":
    raise SystemExit(main())
