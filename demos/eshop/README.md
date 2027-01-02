# eShop ordering domain on S++

<!-- facts:begin (generated from demos/facts.json by tools/demo_facts.py; do not edit) -->

**S++ at a glance**

| | |
| --- | --- |
| Original | eShop Ordering.Domain (dotnet/eShop), C#, MIT. 170 lines in scope (layout-neutral). |
| S++ lines | 156 effective lines: 51 declarations, 105 logic. S++ is 0.92 of the original. Counted by one layout-neutral rule on both sides (tools/loc.py): code lines only, no blanks, comments or imports, a wrapped statement counts once. |
| Equivalence | 69,669 steps, 554,612 compared fields, 210 steps with a classified difference on rejection, 0 unexplained differences against the original C#. |
| Performance | PostgreSQL throughput has not been published for this example. |
| Deployment | S++ Community supports single-process execution. Enterprise adds distributed routing and transaction coordination (built on open-source Seata and DTM), with sagas and TCC settlement. Deployment options depend on the example and target. See the recorded runs for tested configurations. |
| Advantages | Concise: 0.92 of the original size, with the equivalence evidence above. |

<!-- facts:end -->

[eShop](https://github.com/dotnet/eShop) is Microsoft's reference .NET e-commerce application (MIT). This directory holds the business logic of its `Ordering.Domain` project rewritten in S++: the order aggregate with its status transitions and guards, the order-item merge and discount rule, and the buyer with its payment methods. The S++ version is checked against the original C# on 69,669 steps with 0 differences.

| What | Where |
| --- | --- |
| S++ source, assembled (one file, 156 code lines) | [`spp/ordering.spp`](spp/ordering.spp), APP declaration [`spp/ordering.app`](spp/ordering.app) |
| The same source in parts: declarations, 6 checks, 11 calculates, 12 scenarios | [`parts/`](parts/), [`frag/`](frag/) (`tools/assemble.sh` joins them) |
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

* **69,669 steps, 554,612 compared fields, 0 unexplained differences.** The oracle runs 14,523 command sequences (every sequence of up to four of the six status commands with 0, 1 or 3 items, add-item grids, discount at the line-total boundary, totals with random decimals of scale 0 to 6, stock-rejected subsets, buyer guards). Each step becomes one S++ scenario call: state before plus command gives state after, event and rejection. See [`evidence/difftest.txt`](evidence/difftest.txt).
* **One classified difference across 210 steps.** When `AddOrderItem` merges into an existing line, the C# stores the higher discount first and validates the units afterwards (`AddUnits` throws for negative units), so the order object is left half changed. S++ rejects with no state change. The only callers (`CreateOrderCommandHandler`, `CreateOrderDraftCommandHandler`) build a fresh `Order` and discard it when the call throws, before anything is saved, so the half-changed object is never observable. In these steps the comparison expects the unchanged state. The other throwing methods throw before they change anything.
* **The grid catches deliberate bugs.** Ten one-line mutants were put into the S++ one at a time; each one changes results. See [`evidence/mutants.txt`](evidence/mutants.txt).
* **Size, counted the same layout-neutral way on both sides: 170 lines of C# become 156 lines of S++ (0.92).** Logic 93 vs 105 (1.13), declarations 77 vs 51 (0.66). The C# side counts the methods translated plus the data they need (fields, the status enum, the seven domain events and the exception, which S++ declares as `DomainEvent`, `EventKind` and `RejectionCode`); out-of-scope members are left out, line ranges in [`tools/loc-slice.txt`](tools/loc-slice.txt). The S++ logic is longer than the C# because 6 of the 12 scenarios only alias one calculate (`Scenario x = calc;`; the C# method is its own entry point) and the total is a loop where C# has `Sum`; both are recorded as language-gap proposals. Counting rule (since 2026-12-10, layout-neutral, identical on both sides and in every language): blank lines, comment lines, imports and lines that hold only delimiters (`{`, `}`, `)`, `];`, `});`, Ruby `end`) are not counted, and a statement or declaration wrapped over several lines counts as one line, so line breaks and brace placement do not change the numbers. The rule is written at the top of [`tools/loc.py`](tools/loc.py). See [`evidence/loc.txt`](evidence/loc.txt).
* The comparison covers the synthetic grid. It is evidence, not a proof of equivalence.

## How the S++ models the aggregate

* The order lines and the payment methods are plain lists (`OrderLine[]`, `PaymentMethod[]`). `AddOrderItem` receives the new item as a scalar `OrderLine` next to the list, finds the existing line with one filter, `orderLines[productNumber == orderLine.productNumber].first`, and either updates that element in place (higher discount, added units) or appends the item with `orderLines += orderLine`. `VerifyOrAddPaymentMethod` tests `paymentMethods[token == paymentRequest.token].length == 0` and appends. The item count the events report is `orderLines.length`; no counter is stored.
* The Order constructor's key, buyer and payment method arguments are the `Order`'s own fields in the request; the user arguments (`NewOrder`) go to the order-started event, copied by `take NewOrder as DomainEvent { mapsame; }` and `domainEvent = newOrder;`. The payment method that `VerifyOrAddPaymentMethod` returns, and its event, are named by the method's token (unique, since the C# uses `SingleOrDefault`); the adapter checks that the oracle's returned method has that token.
* Money is `BigDecimal(40,8,HALF_UP)`. The domain does not round: products and sums are exact for the scales of the grid (up to 7), so the rounding mode is never exercised. The C# `decimal` range limit is the `TOTAL_OVERFLOW` rejection (one case).
* The status description is display text. S++ returns `descriptionKind`, plus a `stockRejected` flag on each line, and the adapter applies the APP format template (fixed texts; the rejected names joined with a comma) and asserts it equals the original text. The template itself is therefore not tested by S++.
* Blank strings (`string.IsNullOrWhiteSpace`) arrive as boolean fields, nullable ints as `has*` flags, enums in upper snake case; id fields are called `...Number`.

```spp
atomic check checkLineAddition(OrderLine[], OrderLine) {
    OrderLine existing = orderLines[productNumber == orderLine.productNumber].first;
    if (existing == null) {
        require(orderLine.units > 0, RejectionCode.INVALID_UNITS);
        require(orderLine.unitPrice * orderLine.units >= orderLine.discount, RejectionCode.DISCOUNT_EXCEEDS_TOTAL);
    } else {
        require(orderLine.discount <= existing.discount || orderLine.discount >= 0, RejectionCode.INVALID_DISCOUNT);
        require(orderLine.units >= 0, RejectionCode.INVALID_UNITS_ADDED);
    }
}
```

### Not covered

`int` overflow of units, decimals with scale above 7 or above 28 digits (except the one overflow case), null product names, the `SingleOrDefault` exception (not reachable through `AddOrderItem` or `VerifyOrAddPaymentMethod`) and `OrderDate`.

## How the comparison is built

1. `tools/gen-cases.py` writes the seeded grid of command sequences (`tools/unpack.sh` unpacks the stored one).
2. `tools/build-oracle.sh` downloads the pinned source and builds `oracle/driver`, which compiles the unmodified `Ordering.Domain` sources with a glob include (the upstream project file is not used, because its NuGet source mapping does not resolve outside the repository). It runs each sequence and prints the state before and after every step, the events and the exception. `tools/run-oracle.sh` writes `expected/grid.jsonl`; regenerating it gives a byte-identical file.
3. `tools/build-spp.sh` generates Java from `spp/` with the S++ Community CLI and compiles it. `tools/es_cases.py` turns every step into a scenario request and the expected values; it changes representation only.
4. `tools/difftest.py` runs every request with `tools/runner/SppRunner.java` (which also reports the rejection code) and compares each field.

The first drafts of the calculates came from a local code model trained on S++, working from one rule card per C# method; the lead model rewrote them and wrote the checks. The compile gate could not see the semantic mistakes (a loop over all rows instead of the used rows, a use before set); the grid did. A later review replaced the drafts' index loops, scratch contract and counters with filters, in-place updates and `.length` (294 to 210 lines), with the same grid result.

## Run it

Last checked with the S++ Community CLI built from spp-basic main 5e34bb28 (current syntax: `decimal(p,s,mode)`, filters `[a == b]`, `+= 1`, `x.roundHalfUp(n)`, `Scenario name = calculate;`). The recorded test counts below are unchanged by that migration.

Requirements: Git, curl, Python 3.9 or newer, JDK 25, the S++ Community CLI jar, a Maven repository with H2 2.2.224, MyBatis 3.5.15, jakarta.annotation-api 2.1.1, jakarta.validation-api 3.0.2, swagger-annotations 2.2.17 and jackson-databind-nullable 0.2.6; for the oracle, the .NET 11 SDK (`dotnet` on the path).

```bash
export JAVA_HOME=/path/to/jdk-25
export BASIC_CLI_JAR=/path/to/spp-basic-cli.jar
export SDK_M2=/path/to/maven/repository        # default ~/.m2/repository

# Use the checked-in model. Run tools/assemble.sh only to rebuild it from fragments.
# Assembly overwrites spp/ordering.spp and spp/ordering.app.
tools/unpack.sh && tools/build-spp.sh && python3 tools/es_cases.py grid
python3 tools/difftest.py --domain ordering --models demo.ordering.ordering.model --app orderingApp \
    --cases .scratch/cases.jsonl --expected .scratch/expected.jsonl

# Optional: rebuild the original's results (downloads eShop from GitHub and MediatR from nuget.org)
python3 tools/gen-cases.py && tools/build-oracle.sh && tools/run-oracle.sh cases/grid.jsonl expected/grid.jsonl

# Optional: mutation check and line counts
tools/mutants.sh
python3 tools/loc.py .upstream/eshop < tools/loc-slice.txt    # original, decl/logic
python3 tools/loc.py --spp spp/ordering.spp                   # S++, decl/logic
```

`ES_URL` selects another download location for the source.
