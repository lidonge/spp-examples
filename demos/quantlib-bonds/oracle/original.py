#!/usr/bin/env python3
"""Run the unmodified QuantLib (Python bindings of the C++ library) on JSON-lines cases and print the results."""
import json
import sys

import QuantLib as ql

CALENDARS = {"null": ql.NullCalendar, "weekends": ql.WeekendsOnly}
CONVENTIONS = {"UNADJUSTED": ql.Unadjusted, "FOLLOWING": ql.Following, "MODIFIED_FOLLOWING": ql.ModifiedFollowing,
               "PRECEDING": ql.Preceding, "MODIFIED_PRECEDING": ql.ModifiedPreceding}
RULES = {"BACKWARD": ql.DateGeneration.Backward, "FORWARD": ql.DateGeneration.Forward, "ZERO": ql.DateGeneration.Zero}


def date(text):
    year, month, day = (int(p) for p in text.split("-"))
    return ql.Date(day, month, year)


def iso(value):
    return f"{value.year():04d}-{value.month():02d}-{value.dayOfMonth():02d}"


def counter(case):
    kind = case["counter"]
    if kind == "ACT360":
        return ql.Actual360()
    if kind == "ACT365F":
        return ql.Actual365Fixed()
    if kind == "ACT_ISDA":
        return ql.ActualActual(ql.ActualActual.ISDA)
    if kind == "ACT_AFB":
        return ql.ActualActual(ql.ActualActual.AFB)
    convention = {"USA": ql.Thirty360.USA, "BOND": ql.Thirty360.BondBasis, "EURO": ql.Thirty360.European,
                  "ITALIAN": ql.Thirty360.Italian, "NASD": ql.Thirty360.NASD, "ISDA": ql.Thirty360.ISDA,
                  "GERMAN": ql.Thirty360.German}[kind[2:]]
    return ql.Thirty360(convention, date(case["termination"])) if kind[2:] in ("ISDA", "GERMAN") else ql.Thirty360(convention)


def calendar(case):
    cal = CALENDARS[case["calendar"]]()
    cal.resetAddedAndRemovedHolidays()  # the calendar implementation is shared by all instances
    for day in case["holidays"]:
        cal.addHoliday(date(day))
    return cal


def schedule(case):
    first = date(case["first"]) if case["first"] else ql.Date()
    nxt = date(case["nextToLast"]) if case["nextToLast"] else ql.Date()
    return ql.Schedule(date(case["effective"]), date(case["termination"]), ql.Period(case["months"], ql.Months), calendar(case),
                       CONVENTIONS[case["convention"]], CONVENTIONS[case["terminationConvention"]], RULES[case["rule"]],
                       case["endOfMonth"], first, nxt)


def daycount(case):
    counter_ = counter(case)
    a, b = date(case["from"]), date(case["to"])
    return {"days": counter_.dayCount(a, b), "fraction": repr(counter_.yearFraction(a, b))}


def dates(case):
    return {"dates": [iso(d) for d in schedule(case)]}


def bond(case):
    plan = schedule(case)
    instrument = ql.FixedRateBond(0, 100.0, plan, [case["rate"]], counter(case), CONVENTIONS[case["paymentConvention"]])
    coupons, redemption = [], None
    for flow in instrument.cashflows():
        coupon = ql.as_fixed_rate_coupon(flow)
        if coupon is None:
            redemption = {"date": iso(flow.date()), "amount": repr(flow.amount())}
        else:
            coupons.append({"start": iso(coupon.accrualStartDate()), "end": iso(coupon.accrualEndDate()),
                            "payment": iso(coupon.date()), "amount": repr(coupon.amount())})
    return {"coupons": coupons, "redemption": redemption,
            "accrued": repr(instrument.accruedAmount(date(case["settlement"])))}


UNITS = {"daycount": daycount, "schedule": dates, "bond": bond}


def main():
    for line in sys.stdin:
        case = json.loads(line)
        try:
            print(json.dumps(UNITS[case["unit"]](case)), flush=True)
        except RuntimeError:
            print(json.dumps({"error": True}), flush=True)


if __name__ == "__main__":
    main()
