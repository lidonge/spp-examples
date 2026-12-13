#!/usr/bin/env python3
"""Run the unmodified tariff-core engine functions on JSON-lines cases and print their results."""
from datetime import date, datetime, time, timezone
from decimal import Decimal
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".scratch/upstream/src"))
from tariff_core.engine.blocks import allocate_blocks, block_period_key  # noqa: E402
from tariff_core.engine.rates import _rate, select_component  # noqa: E402
from tariff_core.models import (  # noqa: E402
    BlockPeriod, BlockTier, Blocks, Commodity, DemandComponent, DemandMeasure, DemandMethod, DemandUnit,
    Direction, FixedComponent, FixedLabel, FixedUnit, HolidayTreatment, Holidays, MonthDay, PlanVersion,
    RateSource, Register, Season, UsageComponent, Window)
from tariff_core.schedule import season_at  # noqa: E402


def clock(text):
    hour, minute = text.split(":")[:2]
    return time(int(hour), int(minute))


def blocks(case):
    tiers = tuple(BlockTier(Decimal(t["rate"]), None if t["upTo"] is None else Decimal(t["upTo"])) for t in case["tiers"])
    structure = Blocks(BlockPeriod(case["period"]), case["prorate"], tiers)
    try:
        result = allocate_blocks(structure, Decimal(case["quantity"]), used=Decimal(case["used"]),
                                 period_days=Decimal(case["periodDays"]))
    except ValueError:
        return {"error": True}
    return {"charges": [{"tier": t.tier_index, "quantity": str(t.quantity), "rate": str(t.rate)} for t in result]}


def key(case):
    return {"key": list(block_period_key(case["period"], date.fromisoformat(case["day"]),
                                         date.fromisoformat(case["billingStart"])))}


def component(spec):
    if spec["kind"] == "fixed":
        return FixedComponent(FixedLabel.SUPPLY, FixedUnit.PER_DAY, Decimal(spec["rate"]), register=Register(spec["register"]))
    if spec["kind"] == "demand":
        return DemandComponent(DemandMethod.MAX_INSTANT, DemandMeasure.KW, DemandUnit.PER_KW_PER_MONTH, Decimal("1"))
    schedule = None
    if spec["windows"] is not None:
        schedule = tuple(Window(frozenset(w["days"]), (clock(w["start"]), clock(w["end"]))) for w in spec["windows"])
    rate = None if spec["rate"] is None else Decimal(spec["rate"])
    if spec["source"] is not None:
        s = spec["source"]
        rate = RateSource(s["entity"], Decimal(s["multiplier"]), Decimal(s["adder"]), Decimal(s["unitScale"]))
    structure = None
    if spec["blocks"] is not None:
        structure = Blocks(BlockPeriod.DAY, False, (BlockTier(Decimal(spec["blocks"]), None),))
    return UsageComponent(direction=Direction(spec["direction"]), register=Register(spec["register"]),
                          schedule=schedule, season=spec["season"], rate=rate, blocks=structure, stack=spec["stack"])


def select(case):
    seasons = {s["name"]: Season(MonthDay(*map(int, s["from"].split("-"))), MonthDay(*map(int, s["to"].split("-"))))
               for s in case["seasons"]}
    plan = PlanVersion(commodity=Commodity.ELECTRICITY, timezone="UTC", seasons=seasons,
                       holidays=Holidays(treatment=HolidayTreatment(case["treatment"])),
                       components=tuple(component(c) for c in case["components"]))
    when = datetime.combine(date.fromisoformat(case["day"]), time(*map(int, case["time"].split(":"))), tzinfo=timezone.utc)
    holidays = frozenset(date.fromisoformat(d) for d in case["holidays"])
    picked = select_component(plan, when, register=Register(case["register"]), direction=Direction(case["direction"]),
                              holidays=holidays)
    result = {"season": season_at(plan, when), "found": picked is not None}
    if picked is not None:
        resolved = None if case["resolved"] is None else {k: Decimal(v) for k, v in case["resolved"].items()}
        rate = _rate(picked[1], resolved)
        result.update(index=picked[0], rate=None if rate is None else str(rate))
    return result


UNITS = {"blocks": blocks, "key": key, "select": select}


def main():
    for line in sys.stdin:
        case = json.loads(line)
        print(json.dumps(UNITS[case["unit"]](case)))


if __name__ == "__main__":
    main()
