# Fixed rate bond: day counts, schedules, coupons

Units compared against QuantLib 1.44 (`QuantLib` Python package, unmodified):

| Unit | Upstream | Input | Compared |
|---|---|---|---|
| Year fraction | `DayCounter.yearFraction` | counter, two dates, termination date | the fraction (tolerance 1e-12) |
| Schedule | `Schedule(...)` | calendar (weekends, holidays), effective and termination date, tenor in months, convention, termination convention, rule, end of month, first and next to last date | every date, or the rejection |
| Fixed rate bond | `FixedRateBond`, `CashFlows::accruedAmount` | schedule plus rate, payment convention, settlement date | coupon accrual start/end, payment date, amount (tolerance 1e-9), redemption date, accrued interest, or the rejection |

Day counters: Actual/360, Actual/365 Fixed, Actual/Actual ISDA, Actual/Actual AFB, 30/360 USA, Bond Basis, European, Italian, NASD, ISDA and German.
Conventions: Unadjusted, Following, Modified Following, Preceding, Modified Preceding. Rules: Backward, Forward, Zero.
Face value is 100, one coupon per schedule period, redemption at face on the adjusted last date.

Rejections (the original raises): termination not after effective, a negative tenor, a first or next to last date outside the allowed range or combined with
a zero rule or zero tenor, the zero rule with a positive tenor and the end of month flag (QuantLib reads the end of month state of a null seed date), fewer than two
dates after adjustment, and a coupon whose accrual start is after its end. The S++ returns a named reason for each.

QuantLib behaviours reproduced: the end of month flag is ignored for tenors under one month (and for the zero tenor); in a schedule, a date that collapses onto its
neighbour after adjustment is skipped, as are a next to last or second date that is not strictly inside; the end of month rule adjusts the dates between the first and the last
with the month end of the unadjusted date.

Not translated: the Actual/Actual ISMA counter and the regular-period bookkeeping, the CDS, Twentieth and IMM date rules, ex-coupon handling, other calendars than weekends plus a holiday list, and pricing.
