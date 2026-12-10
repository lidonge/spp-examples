# eShop ordering domain on S++

[eShop](https://github.com/dotnet/eShop) is Microsoft's reference .NET e-commerce application (MIT). This directory holds the business logic of its `Ordering.Domain` project rewritten in S++: the order aggregate with its status transitions and guards, the order-item merge and discount rule, and the buyer with its payment methods. The S++ version is checked against the original C# on 69,669 steps with 0 differences.

| What | Where |
| --- | --- |
| S++ source, assembled (one file, 294 code lines) | [`spp/ordering.spp`](spp/ordering.spp), APP declaration [`spp/ordering.app`](spp/ordering.app) |
| The same source in parts: declarations, 6 checks, 15 calculates, 12 scenarios | [`parts/`](parts/), [`frag/`](frag/) (`tools/assemble.sh` joins them) |
| Case grid and the original code's results (gzip, 8.7 MB and 33 MB unpacked) | [`cases/grid.jsonl.gz`](cases/grid.jsonl.gz), [`expected/grid.jsonl.gz`](expected/grid.jsonl.gz) |
| Oracle driver: a C# console program compiled with the original sources | [`oracle/driver/`](oracle/driver/) |
| Comparison, mutation check and line counts | [`evidence/`](evidence/) |
| Scripts | [`tools/`](tools/) |

The original C# is not copied into this repository. `tools/fetch-upstream.sh` downloads it at the pinned commit `f75cb1d7f56b6a65dbe0eb578a3e8317a542d6bd` (main, 2026-11-30). eShop is licensed under the MIT License, and so is this translation. See [`NOTICE`](NOTICE) and [`LICENSE`](LICENSE).

## What the slice does

* **Order.** Creation (raises the order-started event), `AddOrderItem` (a new line is validated; an existing product is merged: the higher discount wins and the units add up), the status commands (awaiting validation, stock confirmed, paid, shipped, cancelled), cancelling when stock is rejected for some products, the order total, and the payment-method-verified command.
* **Order item.** The guards on units, price and discount.
* **Buyer.** The constructor guards and `VerifyOrAddPaymentMethod` (find the method by token or add it).
* **Domain events** are outputs: each command reports the kind and payload of the event it raises.

The C# throws exceptions for invalid input. In S++ those are 10 named rejections (`INVALID_UNITS`, `DISCOUNT_EXCEEDS_TOTAL`, `INVALID_DISCOUNT`, `INVALID_UNITS_ADDED`, `SHIP_NOT_PAID`, `CANCEL_AFTER_PAYMENT`, `BLANK_PAYMENT_TOKEN`, `BLANK_BUYER_IDENTITY`, `BLANK_BUYER_NAME`, `TOTAL_OVERFLOW`); a rejected scenario leaves the order untouched, because the checks run before the calculates.

Out of scope: EF Core persistence, the MediatR pipeline and handlers, integration events, the API host, and `OrderDate` (it is `UtcNow`).

## Results

* **69,669 steps, 703,447 compared fields, 0 differences.** The oracle runs 14,523 command sequences (every sequence of up to four of the six status commands with 0, 1 or 3 items, add-item grids, discount at the line-total boundary, totals with random decimals of scale 0 to 6, stock-rejected subsets, buyer guards). Each step becomes one S++ scenario call: state before plus command gives state after, event and rejection. See [`evidence/difftest.txt`](evidence/difftest.txt).
* **One classified departure (210 steps).** When `AddOrderItem` merges into an existing line, the C# stores the higher discount first and validates the units afterwards (`AddUnits` throws for negative units), so the order object is left half changed. S++ rejects with no state change. The only callers (`CreateOrderCommandHandler`, `CreateOrderDraftCommandHandler`) build a fresh `Order` and discard it when the call throws, before anything is saved, so the half-changed object is never observable. In these steps the comparison expects the unchanged state. The other throwing methods throw before they change anything.
* **The grid catches deliberate bugs.** Eight one-line mutants were put into the S++ one at a time. See [`evidence/mutants.txt`](evidence/mutants.txt).
* **Size: 228 lines of C# become 294 lines of S++, so the S++ is larger (1.29 times).** The C# count covers the four classes translated (`Order`, `OrderItem`, `Buyer`, `PaymentMethod`); the S++ spells out the loops that locate, merge and sum the order lines and payment methods, which are list operations in the C#. See [`evidence/loc.txt`](evidence/loc.txt).
* The comparison covers the synthetic grid. It is evidence, not a proof of equivalence.

## How the S++ models the aggregate

* The order lines and the payment methods are plain lists (`OrderLine[]`, `PaymentMethod[]`) holding the used rows only. `AddOrderItem` receives the new item as a separate `NewLine`, then locates, checks, merges or appends it with `OrderLine[] += {...}`; `VerifyOrAddPaymentMethod` appends with `PaymentMethod[] += {...}`. `Order.itemCount` and `Buyer.methodCount` are kept because the domain events report them.
* Money is `BigDecimal(40,8,HALF_UP)`. The domain does not round: products and sums are exact for the scales of the grid (up to 7), so the rounding mode is never exercised. The C# `decimal` range limit is the `TOTAL_OVERFLOW` rejection (one case).
* The status description is display text. S++ returns `descriptionKind`, plus a `stockRejected` flag on each line, and the adapter applies the APP format template (fixed texts; the rejected names joined with a comma) and asserts it equals the original text. The template itself is therefore not tested by S++.
* Blank strings (`string.IsNullOrWhiteSpace`) arrive as boolean fields, nullable ints as `has*` flags, enums in upper snake case; id fields are called `...Number`.

```spp
atomic check checkLineAddition(LineSearch) {
    require(LineSearch.found || LineSearch.newUnits > 0, RejectionCode.INVALID_UNITS);
    require(LineSearch.found || LineSearch.newTotal >= LineSearch.newDiscount, RejectionCode.DISCOUNT_EXCEEDS_TOTAL);
    require(!LineSearch.found || LineSearch.newDiscount <= LineSearch.existingDiscount || LineSearch.newDiscount >= 0, RejectionCode.INVALID_DISCOUNT);
    require(!LineSearch.found || LineSearch.newUnits >= 0, RejectionCode.INVALID_UNITS_ADDED);
}
```

### Not covered

`int` overflow of units, decimals with scale above 7 or above 28 digits (except the one overflow case), null product names, the `SingleOrDefault` exception (not reachable through `AddOrderItem` or `VerifyOrAddPaymentMethod`) and `OrderDate`.

## How the comparison is built

1. `tools/gen-cases.py` writes the seeded grid of command sequences (`tools/unpack.sh` unpacks the stored one).
2. `tools/build-oracle.sh` downloads the pinned source and builds `oracle/driver`, which compiles the unmodified `Ordering.Domain` sources with a glob include (the upstream project file is not used, because its NuGet source mapping does not resolve outside the repository). It runs each sequence and prints the state before and after every step, the events and the exception. `tools/run-oracle.sh` writes `expected/grid.jsonl`; regenerating it gives a byte-identical file.
3. `tools/build-spp.sh` generates Java from `spp/` with the S++ Community CLI and compiles it. `tools/es_cases.py` turns every step into a scenario request and the expected values; it changes representation only.
4. `tools/difftest.py` runs every request with `tools/runner/SppRunner.java` (which also reports the rejection code) and compares each field.

The first drafts of the 15 calculates came from a local code model trained on S++, working from one rule card per C# method: 6 were kept as drafted, 4 after edits and 5 were rewritten by the lead model, which also wrote the 6 checks. The compile gate could not see the semantic mistakes (a loop over all rows instead of the used rows, a use before set); the grid did.

## Run it

Requirements: Git, curl, Python 3.9 or newer, JDK 25, the S++ Community CLI jar, a Maven repository with H2 2.2.224, MyBatis 3.5.15, jakarta.annotation-api 2.1.1, jakarta.validation-api 3.0.2, swagger-annotations 2.2.17 and jackson-databind-nullable 0.2.6; for the oracle, the .NET 11 SDK (`dotnet` on the path).

```bash
export JAVA_HOME=/path/to/jdk-25
export BASIC_CLI_JAR=/path/to/spp-basic-cli.jar
export SDK_M2=/path/to/maven/repository        # default ~/.m2/repository

# S++ against the stored results of the original
tools/unpack.sh && tools/assemble.sh && tools/build-spp.sh && python3 tools/es_cases.py grid
python3 tools/difftest.py --domain ordering --models demo.ordering.ordering.model --app orderingApp \
    --cases .scratch/cases.jsonl --expected .scratch/expected.jsonl

# Optional: rebuild the original's results (downloads eShop from GitHub and MediatR from nuget.org)
python3 tools/gen-cases.py && tools/build-oracle.sh && tools/run-oracle.sh cases/grid.jsonl expected/grid.jsonl

# Optional: mutation check and line counts
tools/mutants.sh
python3 tools/loc.py .upstream/eshop < tools/loc-slice.txt
python3 tools/loc.py --spp spp/ordering.spp
```

`ES_URL` selects another download location for the source.
