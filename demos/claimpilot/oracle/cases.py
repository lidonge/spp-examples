"""Seeded fixtures shared by the upstream oracle and generated S++ scenarios."""
from itertools import islice
import random
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = ROOT / ".scratch/upstream"
PRODUCTS = UPSTREAM / "src/main/resources/seed/products.json"
UNITS = ("rating", "endorsement", "claim")
COUNT = 1440
SECOND = 1_000_000
DAY = 86_400 * SECOND
YEAR = 365 * DAY
ENDORSEMENT = "00000000-0000-0000-0000-000000000123"
PREVIOUS = "00000000-0000-0000-0000-000000000456"


def rating_cases(rng):
    for i in range(COUNT):
        health = i % 2 == 0
        base_boundary = rng.choice([30_000_000, 50_000_000, 100_000_000])
        insured = (base_boundary + rng.choice([-1, 0, 1]) if i % 3 else rng.randrange(1, 160_000_000))
        if health:
            numeric = {
                "age": rng.choice([0, 25, 35, 45, 60, 100]) + rng.choice([0, 0, 0.01, -0.01]),
                "members": rng.choice([1, 2, 4, 8]) + rng.choice([0, 0, 0.01, -0.01]),
            }
            categorical = {"region": rng.choice(["METRO", "TIER2", "TIER3"])}
            riders = ["CRITICAL_ILLNESS", "MATERNITY"]
        else:
            numeric = {
                "claimFreeYears": rng.randrange(0, 12),
                "engineCc": rng.choice([800, 1000, 1500, 2000]) + rng.choice([0, 0, 0.01, -0.01]),
                "vehicleAgeYears": rng.choice([1, 3, 5, 10, 15]) + rng.choice([0, 0, 0.01, -0.01]),
            }
            categorical = {"fuel": rng.choice(["PETROL", "DIESEL", "CNG", "EV"])}
            riders = ["ROADSIDE", "ZERO_DEP"]
        if i % 13 < 3:
            insured = rng.choice([1, 125, 500, 625, 750, 4000, 55_001])
        mode = (i // 2) % 31
        if mode == 0:
            insured = 0
        elif mode == 1:
            numeric.pop("age" if health else "engineCc")
        elif mode == 2:
            categorical.clear()
        elif mode == 3:
            categorical = dict.fromkeys(categorical, "UNKNOWN")
        elif mode == 4:
            riders = ["UNKNOWN"]
        else:
            riders = [rider for rider in riders if rng.randrange(2)]
        if mode in (5, 6) and not health:
            numeric["claimFreeYears"] = -1 if mode == 5 else 1.25
        if mode == 7 and not health:
            numeric.pop("claimFreeYears")
        yield dict(productId="health-shield" if health else "motor-secure",
                   sumInsuredMinor=insured, numeric=numeric, categorical=categorical, riders=riders)


def rating_request(raw, products):
    product = products[raw["productId"]]
    table = product["rating"]
    numeric = raw["numeric"]
    categorical = raw["categorical"]

    def bands(table):
        return [dict(upper=band["upTo"] or 0, openEnded=band["upTo"] is None, factor=band["value"])
                for band in table["bands"]]

    loadings = {rider["code"]: rider["loadingPct"] for rider in product["riders"]}
    return {"rating": dict(
        productLine=product["line"], sumInsuredMinor=raw["sumInsuredMinor"], baseBands=bands(table["baseRatePerMille"]),
        numericFactors=[
            dict(step=key, supplied=key in numeric, value=numeric.get(key, 0), bands=bands(factor_table))
            for key, factor_table in sorted(table["bandFactors"].items())
        ],
        categoryFactors=[
            dict(step=key, supplied=key in categorical, known=categorical.get(key) in values,
                 factor=values.get(categorical.get(key), 0))
            for key, values in sorted(table["categoryFactors"].items())
        ],
        riderFactors=[dict(step=f"rider {code}", known=code in loadings, loadingPct=loadings.get(code, 0))
                      for code in sorted(set(raw["riders"]))],
        ageSupplied="age" in numeric, age=numeric.get("age", 0),
        yearsSupplied="claimFreeYears" in numeric, years=numeric.get("claimFreeYears", 0),
        minimumMinor=table["minPremiumMinor"], taxPct=table["taxPct"])}


def endorsement_cases(rng):
    # Half-even ties of both signs, including cutovers one microsecond off the tie.
    for offset in (-SECOND, 0, 1, SECOND):
        for delta in (-5, -3, -1, 1, 3, 5):
            yield dict(
                rows=[dict(rowId=1, validFrom=0, validTo=YEAR, recordedFrom=2, current=True,
                           productVersion=1, sumInsuredMinor=1000, annualPremiumMinor=1000,
                           repricedMinor=1000 + delta, reason="bind", endorsementRef="")],
                effective=YEAR // 2 + offset, now=2, cancel=False, insuredChange=True,
                newSumInsuredMinor=2000, endorsementRef=ENDORSEMENT)
    for i in range(COUNT - 24):
        rows = []
        start = rng.randrange(-10, 10) * DAY
        for j in range(1 + i % 5):
            end = start + rng.choice([1, 30, 90, 182, 365]) * DAY + rng.randrange(SECOND)
            premium = rng.randrange(1000, 4_000_000)
            rows.append(dict(rowId=j + 1, validFrom=start, validTo=end,
                             recordedFrom=rng.randint(-10, 10) * DAY + rng.randrange(SECOND),
                             current=i % 19 != 0, productVersion=j + 1,
                             sumInsuredMinor=rng.randrange(10_000, 150_000_000), annualPremiumMinor=premium,
                             repricedMinor=max(0, premium + rng.randrange(-4_000_000, 4_000_000)),
                             reason="bind" if j == 0 else rng.choice(["endorsement", "renewal"]),
                             endorsementRef="" if j == 0 else PREVIOUS))
            start = end + (rng.randrange(DAY) if i % 7 == 0 else 0)
        first = rows[0]["validFrom"]
        last = rows[-1]["validTo"]
        effective = rng.choice([first - 1, first, last - 1, last, rng.randrange(first, last),
                                *[row["validFrom"] for row in rows], *[row["validTo"] - 1 for row in rows]])
        for old in rows[:i % 4]:
            rows.append(dict(old, rowId=old["rowId"] + 10, current=False, recordedFrom=last))
        rng.shuffle(rows)
        cancel = i % 4 == 0
        yield dict(rows=rows, effective=effective, now=rng.randint(-10, 10) * DAY,
                   cancel=cancel, insuredChange=(not cancel if i % 23 else cancel),
                   newSumInsuredMinor=0 if i % 29 == 0 else rng.randrange(1, 150_000_000),
                   endorsementRef=ENDORSEMENT)


def endorsement_request(raw):
    rows = [dict(row, reason=row["reason"].upper()) for row in raw["rows"]]
    return {"endorsement": dict(raw, rows=rows)}


def claim_cases(rng):
    for i in range(COUNT):
        limit = rng.randrange(1000, 20_000_000)
        deductible = rng.choice([0, rng.randrange(1, limit)])
        stp_limit = rng.choice([limit // 2, limit, limit * 2])
        family = i % 12
        claimed = max(1, rng.choice([deductible - 1, deductible, deductible + 1, limit - 1, limit, limit + 1,
                                    stp_limit, stp_limit + 1, rng.randrange(1, 25_000_000)]))
        age_min = rng.choice([0, 15, 30])
        delay_max = rng.choice([1, 7, 30])
        docs = rng.randrange(0, 4)
        age = age_min
        delay = delay_max
        prior = 0
        uploaded = docs
        fraud = 0.299999
        if family == 0:
            claimed = deductible + 1
            stp_limit = limit
        elif family == 1:
            age -= 1
        elif family == 2:
            delay += 1
        elif family == 3:
            prior = 1
        elif family == 4:
            docs = 2
            uploaded = 1
        elif family == 5:
            fraud = 0.3
        elif family == 6:
            fraud = 0.6
        elif family == 7:
            fraud = 0.599999
        elif family == 8:
            age -= 1
            delay += 1
            prior = 2
            docs = 2
            uploaded = 0
            fraud = 0.9
        reserve = max(0, min(claimed, limit) - deductible)
        assessment = rng.choice([-1, 0, 1, reserve // 2, reserve, reserve + 1])
        yield dict(claimCase=dict(
            claimedMinor=claimed, limitMinor=limit, deductibleMinor=deductible, stpLimitMinor=stp_limit,
            ageDays=age, delayDays=delay, minPolicyAgeDays=age_min, maxReportDelayDays=delay_max,
            priorClaimsInWindow=prior, documentsUploaded=uploaded, documentsRequired=docs,
            fraudScore=fraud, stpMaxFraudScore=0.3, investigateFraudScore=0.6,
            assess=i % 7 != 0, assessmentMinor=assessment, gatewayApproved=i % 5 != 0),
            attemptSettlement=i % 9 != 0 or family == 0, repeat=i % 3 == 0)


def cases(unit, count=COUNT):
    if unit == "rating":
        products = {row["productId"]: row for row in json.loads(PRODUCTS.read_text())}
        raw = rating_cases(random.Random(123))
        bind = lambda row: rating_request(row, products)
    elif unit == "endorsement":
        raw = endorsement_cases(random.Random(456))
        bind = endorsement_request
    elif unit == "claim":
        raw = claim_cases(random.Random(789))
        bind = None
    else:
        raise ValueError(unit)
    for row in islice(raw, count):
        yield row, bind(row) if bind else row
