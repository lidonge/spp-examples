# bed-allocation hospital bed planning on S++

[bed-allocation](https://github.com/TimefoldAI/timefold-quickstarts/tree/main/use-cases/bed-allocation) is the hospital bed planning quickstart of Timefold (Apache-2.0). This directory holds its score calculation (12 constraints over patient stays, beds, rooms and departments) rewritten in S++, checked against the unmodified Java constraint provider on 1,280 random plans (10,259 stays) with 0 differences.

Oracle: TimefoldAI/timefold-quickstarts, commit 7f947ba3fbbecf44a43c62b3bac1d9b99d7c4762, Apache-2.0 licence (`oracle/UPSTREAM-LICENSE`).
Healthcare operations: assigning patient stays to beds. Slice: the score of a plan. The solver itself is not translated.

The oracle runs the upstream domain classes and `BedAllocationConstraintProvider` with Timefold 2.9.0 (`oracle/Driver.java`). The per-constraint analysis of the
solver is an enterprise feature, so the driver scores the plan once with the whole provider and once per constraint with a provider restricted to that constraint. The Timefold service SDK, which the
upstream constraint classes use only for metadata, is not on Maven Central; `oracle/stubs` replaces it with empty stand-ins.

| Unit | Upstream | S++ scenario | Cases |
|---|---|---|---:|
| Plan score | `BedAllocationConstraintProvider` (12 constraints) | `scoreBeds` | 1,280 plans (10,259 stays, 16,640 compared scores) |

`tools/difftest.py` prints plans, stays, compared scores and differences (0 differences). Compared: hard, medium and soft part of each of the 12 constraints and the total.
Fixtures cover shared and non-overlapping nights, same and different genders in `SAME_GENDER`, male-only and female-only rooms, age limits, required and
preferred equipment with duplicates, specialty priorities, unassigned stays and pairs on one bed (see `specs/bedplan.md`).

Mutation check: 32 hand mutants of the S++ (night overlap, pair rules, room limits, weights, age bounds, equipment, specialty priority, totals) are compiled one by one and must
differ from the original (`tools/mutate.py`, result in `evidence/mutants.log`): 32 caught, 0 survived. Two further candidates were removed as equivalent (a room's limit is the same for both
stays of a same-room pair; priority 1 and "no priority above 1" both add 0).

## Lines of code (tools/loc.py, same rule both sides, code lines only)

Upstream: 65 logic lines (constraint provider 38, `Stay` 27) plus 28 declaration lines; S++: 47 logic lines plus 18 declaration lines.

## Run

    export BASIC_CLI_JAR=<fresh Basic CLI> SDK_M2=<Maven cache> MAVEN_REPO=<Maven cache with Timefold core 2.9.0>   # JDK 25
    tools/fetch-upstream.sh && tools/build-oracle.sh && tools/build-spp.sh && tools/difftest.py && tools/mutate.py
    python3 tools/loc.py .scratch/upstream < tools/loc-slice.txt; python3 tools/loc.py --spp spp/bedplan.spp

Checked with the S++ Basic command line built from spp-basic main at commit 5e34bb28 (2026-12-12).
