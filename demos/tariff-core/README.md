# tariff-core utility tariffs on S++

<!-- facts:begin (generated from demos/facts.json by tools/demo_facts.py; do not edit) -->

**S++ at a glance**

| | |
| --- | --- |
| Original | tariff-core (cabberley/tariff-core), Python, MIT. 100 lines in scope (layout-neutral). |
| S++ lines | 89 effective lines: 26 declarations, 63 logic. S++ is 0.89 of the original. Counted by one layout-neutral rule on both sides (tools/loc.py): code lines only, no blanks, comments or imports, a wrapped statement counts once. The original side is logic only, its data declarations are not counted, while the S++ total includes declarations. |
| Equivalence | 3 x 1,280 cases, 11,324 compared fields, 0 differences against the unmodified Python (prorated block quantities compared to 12 decimals). |
| Performance | PostgreSQL throughput has not been published for this example. |
| Deployment | S++ Community supports single-process execution. Enterprise adds distributed routing and transaction coordination (built on open-source Seata and DTM), with sagas and TCC settlement. Deployment options depend on the example and target. See the recorded runs for tested configurations. |
| Advantages | Concise: 0.89 of the original size, with the equivalence evidence above. |

<!-- facts:end -->

[tariff-core](https://github.com/cabberley/tariff-core) is an open-source Python engine for electricity, gas and water tariff plans (MIT). This directory holds its stepped block pricing with pro-rating and its usage rate selection rewritten in S++, checked against the unmodified Python on 3 x 1,280 cases with 0 differences (prorated block quantities compared rounded half-even to 12 decimals, see below).

Oracle: cabberley/tariff-core, commit 28e9335d6dd9eecdf7fa384ceb9141db8d6a746d, MIT licence (`oracle/UPSTREAM-LICENSE`).
Utilities billing: electricity, gas and water tariff plans. Slice: stepped block pricing with pro-rating, and choosing the
applicable usage rate (season, time-of-use window, holiday treatment, dynamic rate source).

The oracle runs the unmodified upstream `allocate_blocks`, `block_period_key`, `select_component`, `_rate` and `season_at`
(Python 3.12 is enough; upstream asks for 3.13 but uses nothing newer; `ORACLE_PYTHON` names the interpreter).

| Unit | Upstream | S++ scenario | Cases |
|---|---|---|---:|
| Block allocation | `allocate_blocks` | `allocate` | 1,280 (285 rejected, 5,574 fields) |
| Block reset key | `block_period_key` | `blockPeriodKey` | 1,280 (1,784 fields) |
| Rate selection | `select_component`, `_rate`, `season_at` | `selectComponent` | 1,280 (3,966 fields) |

`tools/difftest.py` prints cases, rejected cases, compared fields and differences per unit (0 differences in every unit).
Prorated block quantities are compared rounded half-even to 12 decimals, everything else exactly (see `specs/tariff.md`).
Fixtures include no tiers, negative quantity or used amount, a last tier with a limit, seasons that wrap the year end or start and end
on one day, seasons starting or ending on the day searched, windows that wrap midnight, equal start and end, holidays as weekend,
stacked components, other registers and directions, block-priced and dynamic-rate components with and without a resolved value.

Mutation check: 56 hand mutants of the S++ (tier arithmetic, pro-rating factors, validation, reset keys, season bounds and wrap,
window bounds, midnight wrap, holiday rules, component filters, specificity score, rate rules) are compiled one by one and must
differ from the original (`tools/mutate.py`, result in `evidence/mutants.log`).

Compiler gaps: none blocked this slice (the gaps of the py3dbp slice did not occur because every list and decimal read is sent).

## Lines of code (tools/loc.py, same rule both sides, code lines only)

Upstream logic of the translated functions 100 lines (`blocks.py` 38, `rates.py` 29, `schedule.py` 33; the dead branch, finite checks and
no-op `continue` are left out of the count); S++ 63 logic lines (calculates, checks, scenario) plus 26 declaration lines.

## Run

Use Git, Python 3.10+ and JDK 25. The oracle runs under `python3.12` by default. Set `ORACLE_PYTHON` to select another compatible interpreter. Replace the example paths. Set `SDK_M2` to a Maven repository with the dependencies listed in [build-spp.sh](tools/build-spp.sh).

    export JAVA_HOME="/path/to/jdk-25"
    export PATH="$JAVA_HOME/bin:$PATH"
    export BASIC_CLI_JAR="/path/to/spp-basic-cli.jar"
    export SDK_M2="$HOME/.m2/repository"
    tools/fetch-upstream.sh && tools/build-spp.sh && tools/difftest.py && tools/mutate.py
    python3 tools/loc.py .scratch/upstream < tools/loc-slice.txt; python3 tools/loc.py --spp spp/tariff.spp

`tools/loc.py` counts code lines by the same rule on both sides (see the header of the script).

Checked with the S++ Basic command line built from spp-basic main at commit 5e34bb28 (2026-12-12): the comparison and the mutation check were re-run and gave the results above.
