#!/usr/bin/env python3
# Grid of schedule-generation cases for the Fineract oracle driver (cases/grid.tsv).
import itertools, datetime
print("# id principal rate n every freq amort method calcperiod dim diy disbursed")
i = 0
for p, r, n, (ev, fr), am, me, cp, (dim, diy) in itertools.product(
        ["1000", "10000", "12345.67"], ["0", "7", "12.5", "24"], [1, 3, 6, 12, 36], [(1, "MONTHS"), (2, "WEEKS")],
        ["EQUAL_INSTALLMENTS", "EQUAL_PRINCIPAL"], ["DECLINING_BALANCE", "FLAT"],
        ["SAME_AS_REPAYMENT_PERIOD", "DAILY"], [("DAYS_30", "DAYS_360"), ("ACTUAL", "DAYS_365"), ("ACTUAL", "ACTUAL")]):
    i += 1
    d = datetime.date(2024, 1, 1) + datetime.timedelta(days=(i * 37) % 700)
    print("g%04d %s %s %d %d %s %s %s %s %s %s %s" % (i, p, r, n, ev, fr, am, me, cp, dim, diy, d))
