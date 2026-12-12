#!/usr/bin/env python3
"""Run the pinned Java oracle and generated S++ and compare their API projections."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "oracle"))
from cases import COUNT, UNITS, cases


def run(classpath, main, unit, inputs):
    payload = "".join(json.dumps(item) + "\n" for item in inputs)
    proc = subprocess.run(
        ["java", "-cp", classpath.read_text().strip(), main, unit],
        input=payload, text=True, stdout=subprocess.PIPE, cwd=ROOT, check=True,
    )
    result = [json.loads(line.removeprefix("@RESULT ")) for line in proc.stdout.splitlines()
              if line.startswith("@RESULT ")]
    if len(result) != len(inputs):
        raise RuntimeError(f"{main} returned {len(result)} rows for {len(inputs)} cases")
    return result


def normalize(unit, reply):
    if unit == "claim":
        return reply
    facts = reply[unit]
    result = {"outcome": facts["outcome"]}
    if "runtimeError" in reply:
        result["runtimeError"] = reply["runtimeError"]
    if result["outcome"] == "PRICED":
        result.update({field: facts[field] for field in ("netMinor", "taxMinor", "totalMinor")})
        result["breakdown"] = [{field: row[field] for field in ("step", "runningMinor")}
                               for row in facts["breakdown"]]
    elif result["outcome"] == "PLANNED":
        result.update({field: facts[field] for field in ("recordedAt", "premiumDeltaMinor")})
        result["closeIds"] = facts["closeIds"] or []
        result["segments"] = [
            dict({field: row[field] for field in ("validFrom", "validTo", "recordedFrom", "productVersion",
                                                 "sumInsuredMinor", "annualPremiumMinor", "endorsementRef")},
                 reason=row["reason"].lower())
            for row in (facts["segments"] or [])
        ]
    return result


def flatten(value, path=""):
    if isinstance(value, dict):
        for key, child in value.items():
            yield from flatten(child, f"{path}.{key}")
    elif isinstance(value, list):
        yield f"{path}.length", len(value)
        for index, child in enumerate(value):
            yield from flatten(child, f"{path}[{index}]")
    else:
        yield path, value


def compare(unit, expected, actual, inputs):
    comparisons = differences = case_differences = 0
    missing = object()
    for index, (oracle, target) in enumerate(zip(expected, actual, strict=True)):
        left = dict(flatten(oracle))
        right = dict(flatten(normalize(unit, target)))
        fields = left.keys() | right.keys()
        comparisons += len(fields)
        failures = [field for field in sorted(fields)
                    if left.get(field, missing) != right.get(field, missing)]
        if failures:
            case_differences += 1
            if differences < 5:
                print(f"case {index} {json.dumps(inputs[index])}", file=sys.stderr)
                for field in failures[:5]:
                    print(f"  {field} oracle={left.get(field, '<missing>')!r} "
                          f"spp={right.get(field, '<missing>')!r}", file=sys.stderr)
        differences += len(failures)
    print(f"{unit} cases={len(expected)} fields={comparisons} differences={differences} cases_with_differences={case_differences}",
          flush=True)
    outcomes = Counter(row["outcome"] for row in expected)
    print("  " + ", ".join(f"{outcome}={count}" for outcome, count in sorted(outcomes.items())), flush=True)
    return bool(differences)


def check_claim_bounds(build, fixtures, actual):
    for (_, target), reply in zip(fixtures, actual, strict=True):
        balances = reply["balances"]
        if (reply["status"] == "SETTLED" and balances["paid"] > 0
                and balances["reserved"] >= balances["paid"]):
            stale = run(build / "classpath", "SppRunner", "claim", [dict(target, staleReplay=True)])[0]
            expected = dict(reply, staleError="QUANTUM_BOUND_REJECTED")
            if stale != expected:
                raise RuntimeError(f"stale payout changed the journal or bypassed bounds: {stale!r}")
            print("claim stale payout: QUANTUM_BOUND_REJECTED, all balances preserved", flush=True)
            return
    raise RuntimeError("no partial payout fixture with enough reserve for a stale second debit")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("unit", choices=UNITS)
    parser.add_argument("--count", type=int, choices=range(1, COUNT + 1), metavar=f"1..{COUNT}", default=COUNT)
    parser.add_argument("--build", type=Path, help="alternate generated target build directory")
    parser.add_argument("--check-bounds", action="store_true", help="also verify a stale claim payout")
    args = parser.parse_args()
    if args.check_bounds and args.unit != "claim":
        parser.error("--check-bounds requires the claim unit")
    fixtures = list(cases(args.unit, args.count))
    original, target = map(list, zip(*fixtures, strict=True))
    expected = run(ROOT / ".scratch/oracle-classpath", "Original", args.unit, original)
    build = args.build or ROOT / ".scratch" / args.unit
    actual = run(build / "classpath", "SppRunner", args.unit, target)
    differs = compare(args.unit, expected, actual, original)
    if args.check_bounds and not differs:
        check_claim_bounds(build, fixtures, actual)
    return differs


if __name__ == "__main__":
    sys.exit(main())
