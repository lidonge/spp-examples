# bed-allocation hospital bed planning on S++

<!-- facts:begin (generated from demos/facts.json by tools/demo_facts.py; do not edit) -->

**S++ at a glance**

| | |
| --- | --- |
| Original | Timefold quickstarts bed-allocation, Java, Apache-2.0. 93 lines in scope (layout-neutral). |
| S++ lines | 65 effective lines: 18 declarations, 47 logic. S++ is 0.70 of the original. Counted by one layout-neutral rule on both sides (tools/loc.py): code lines only, no blanks, comments or imports, a wrapped statement counts once. |
| Equivalence | 1,280 plans (10,259 stays), 16,640 compared scores, 0 differences against the unmodified Java constraint provider. |
| Performance | PostgreSQL throughput has not been published for this example. |
| Deployment | S++ Community supports single-process execution. Enterprise adds distributed routing and transaction coordination (built on open-source Seata and DTM), with sagas and TCC settlement. Deployment options depend on the example and target. See the recorded runs for tested configurations. |
| Advantages | Concise: 0.70 of the original size, with the equivalence evidence above. |

<!-- facts:end -->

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

Use Git, Python 3.10+ and JDK 25. The oracle also needs Maven 3.9+ and Timefold Solver Core 2.9.0. Set `MAVEN_REPO` separately if the solver and SDK use different caches. Replace the example paths. Set `SDK_M2` to a Maven repository with the dependencies listed in [build-spp.sh](tools/build-spp.sh).

    export JAVA_HOME="/path/to/jdk-25"
    export PATH="$JAVA_HOME/bin:$PATH"
    export BASIC_CLI_JAR="/path/to/spp-basic-cli.jar"
    export SDK_M2="$HOME/.m2/repository"
    export MAVEN_REPO="$SDK_M2"
    tools/fetch-upstream.sh && tools/build-oracle.sh && tools/build-spp.sh && tools/difftest.py && tools/mutate.py
    python3 tools/loc.py .scratch/upstream < tools/loc-slice.txt; python3 tools/loc.py --spp spp/bedplan.spp

Checked with the S++ Basic command line built from spp-basic main at commit 5e34bb28 (2026-12-12).
