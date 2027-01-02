# Tania crop batches (farm management) on S++

<!-- facts:begin (generated from demos/facts.json by tools/demo_facts.py; do not edit) -->

**S++ at a glance**

| | |
| --- | --- |
| Original | Tania (usetania/tania-core), Go, Apache-2.0. 474 lines in scope (layout-neutral). |
| S++ lines | 90 effective lines: 16 declarations, 74 logic. S++ is 0.19 of the original. Counted by one layout-neutral rule on both sides (tools/loc.py): code lines only, no blanks, comments or imports, a wrapped statement counts once. |
| Equivalence | 5,000 operation sequences (23,003 steps), 0 differences against the unmodified Go aggregate. |
| Performance | PostgreSQL throughput has not been published for this example. |
| Deployment | S++ Community supports single-process execution. Enterprise adds distributed routing and transaction coordination (built on open-source Seata and DTM), with sagas and TCC settlement. Supported operations can use QService hosted push groups. Deployment options depend on the example and target. See the recorded runs for tested configurations. |
| Advantages | Conserved value is guaranteed by the language: a quantum transfer cannot create or lose value. Concise: 0.19 of the original size, with the equivalence evidence above. |

<!-- facts:end -->

[Tania](https://github.com/usetania/tania-core) is an open-source farm management system written in Go (Apache-2.0). This directory holds its crop-batch aggregate rewritten in S++: seeding validation, moving plants between growing areas, harvest and dumping, with the batch archived when all plants are gone. The S++ version is checked against the unmodified Go aggregate on 5,000 operation sequences (23,003 steps) with 0 differences.

| What | Where |
| --- | --- |
| S++ source (one file) | [`spp/farm.spp`](spp/farm.spp), APP and PHY declarations [`spp/farm.app`](spp/farm.app), [`spp/farm.phy`](spp/farm.phy) |
| Rule card | [`specs/crop.md`](specs/crop.md) |
| Case grid generator | [`oracle/cases.py`](oracle/cases.py) |
| Oracle: runs the unmodified `Crop` aggregate behind a stub `CropService` and prints the state after every operation | [`oracle/driver.go`](oracle/driver.go) |
| Comparison, mutation check, line counts | [`evidence/`](evidence/) |
| Scripts | [`tools/`](tools/) |

The original Go is not copied into this repository. `tools/fetch-upstream.sh` fetches Tania at the pinned commit `334f10d8dd72cb095d2a1c8f16f440a7f28aaaba` (2021-05-25) and checks its licence file; `tools/build-oracle.sh` builds the driver with Go 1.23 and the dependencies from the pinned `go.mod`. Tania is licensed under the Apache License 2.0, and so is this translation; see [`NOTICE`](NOTICE) and [`LICENSE`](LICENSE).

## Scope
`src/growth/domain/crop.go`, the `Crop` aggregate: `CreateCropBatch` validation, `MoveToArea`, `Harvest`, `Dump`, the `Transition` cases that apply those events, `GetCropType` / `GetHarvestType` / `GetProducedUnit`. Compared per step: error code, ACTIVE / ARCHIVED status, the initial area (initial and current quantity), every moved area (source, initial, current), every harvest store (source area, harvested plants, grams) and every trash entry (source area, plants).

Out of scope: batch-id generation (it needs lower-casing text, see gaps), uuid and time stamps, watering, fertilizing, notes, photos, the event store and the read-side queries, the HTTP layer.

## S++
One `Plot` entity per area a batch has plants in, with three quantum positions: `qty` (plants now there), `harvested` and `dumped` (plants leaving that area for the harvest store or the trash, which the original keeps as lists keyed by source area). A move, a full harvest and a dump are each one transfer between those positions, so the plant count of a batch is conserved by the runtime and the source needs a `[0, null]` bound. The checks (`shiftAllowed`, `harvestAllowed`, `dumpAllowed`) reproduce the original error order; `planHarvest` and `planDump` compute the archive status, including the original quirks below. `tools/SppRunner.java` seeds the quantum journal from the case and reads it back; the harness feeds each step's result into the next.

## Results

| Unit | Cases (sequences) | Steps | Compared fields | Differences |
|---|---:|---:|---:|---:|
| Creation checks (`sowBatch`) | 1,000 | 1,000 | 1,000 | 0 |
| Move between areas | 1,000 | 5,543 | 44,227 | 0 |
| Harvest (moves + harvests) | 1,000 | 5,459 | 44,570 | 0 |
| Dump (moves + dumps) | 1,000 | 5,565 | 45,089 | 0 |
| Lifecycle (moves, harvests, dumps) | 1,000 | 5,436 | 44,618 | 0 |
| Total | 5,000 | 23,003 | 179,504 | 0 |

* **0 differences** ([`evidence/difftest.txt`](evidence/difftest.txt)). Over the 22,003 operation steps the original gives 4,731 successes, 5,728 ARCHIVED states and 13 distinct error codes (all codes the three operations can return on this input space, plus the 4 creation codes). Areas: two seeding, two growing, one storage area and one unknown to the area service; quantities are mostly sized from what the batch holds (all of it, one too many). Harvest sizes are multiples of 0.25 (kg or g, or an unknown unit that the original treats as grams), so float32 sums are exact. Not compared: the order of the harvest and trash lists (S++ keeps one row per area; both sides are sorted by source area).
* **The grid catches deliberate bugs.** 26 hand mutants of the S++ (area rules, same-area and zero-quantity checks, whole-stock moves, harvest area type, archive-status rules, dump limits and marks, creation checks) are listed in [`evidence/mutants.txt`](evidence/mutants.txt): all are caught, two by an S++ crash, the rest by differing results.
* **Size: 474 lines of Go become 90 lines of S++ (0.19 times), counted by one layout-neutral rule on both sides.** Logic: 413 against 74 (0.18); the Go side is `CreateCropBatch`, `MoveToArea`, `Harvest`, `Dump`, `validateContainer`, the three code tables and the `Transition` cases of the four events (they include the uuid, time stamp and batch-id plumbing the slice does not port). Declarations: 61 against 16 (0.26); the Go side is the fields and constants of the crop aggregate and its error codes that the slice reads or writes. Counting rule (identical on both sides): blank lines, comment lines, imports and lines that hold only delimiters are not counted, and a statement wrapped over several lines counts once; see [`tools/loc.py`](tools/loc.py), [`tools/loc-slice.txt`](tools/loc-slice.txt) and [`evidence/loc.txt`](evidence/loc.txt).
* The comparison covers a synthetic grid. It is evidence, not a proof of equivalence.

## Original behaviour reproduced on purpose
- After a full harvest of a moved area the "moved areas empty" test inspects only the harvested copy, which is always zero, so the batch is ARCHIVED as soon as the initial area is empty even if other moved areas still hold plants.
- After a dump from a moved area the same test compares the dumped copy against every *other* moved area: with one moved area that still holds plants and an empty initial area the batch is ARCHIVED with plants remaining.
- A PARTIAL harvest moves no plants but creates (or keeps) the harvest store of that area.
- A move out of an area the batch never used is reported before an insufficient quantity, and an insufficient quantity gives the invalid-quantity code.

## What the S++ looks like

A move, a harvest and a dump are one transfer each; the runtime keeps the plant count of the batch:

```spp
quantum update movePlants(Shift, Plot[]) {
    Plot src = plots[area == shift.from].one;
    Plot dst = plots[area == shift.to].one;
    src.qty -> dst.qty : shift.quantity;
}
quantum update dumpPlants(Dump, Plot[]) {
    Plot plot = plots[area == dump.area].one;
    plot.qty -> plot.dumped : dump.quantity;
}
```

## Compiler gap
`plot.grams += x` throws NullPointerException when the decimal is unset (a row appended by `plots += {...}` leaves `grams` null), although the cheat sheet says an unset number reads 0. The harness stores 0 for rows opened by `moveCrop`; the S++ source has no workaround. Reproduced with the S++ Basic compiler built from `main` on 2026-12-12; minimal repro in [`demos/micronaut-insurance/repro`](../micronaut-insurance/repro). No operator converts text to lower case (only `~=` compares ignoring case), so the original batch-id (variety prefix of each word in lower case plus the date) is outside the slice.

## Run

Needs the S++ Basic command line (`BASIC_CLI_JAR`), a Maven repository with the generated-code dependencies (`SDK_M2`), JDK 25, Go 1.23 and network access to GitHub and the Go module proxy:

    tools/fetch-upstream.sh && tools/build-oracle.sh && tools/build-spp.sh && tools/difftest.py && tools/mutate.py
    python3 tools/loc.py .scratch/upstream < tools/loc-slice.txt && python3 tools/loc.py --spp spp/farm.spp
