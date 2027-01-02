# py3dbp 3D bin packing on S++

<!-- facts:begin (generated from demos/facts.json by tools/demo_facts.py; do not edit) -->

**S++ at a glance**

| | |
| --- | --- |
| Original | py3dbp (enzoruiz/3dbinpacking), Python, MIT. 117 lines in scope (layout-neutral). |
| S++ lines | 94 effective lines: 16 declarations, 78 logic. S++ is 0.80 of the original. Counted by one layout-neutral rule on both sides (tools/loc.py): code lines only, no blanks, comments or imports, a wrapped statement counts once. The original side is logic only, its data declarations are not counted, while the S++ total includes declarations. |
| Equivalence | 1,280 cases, 49,646 compared fields, 0 differences against the unmodified Python. |
| Performance | PostgreSQL throughput has not been published for this example. |
| Deployment | S++ Community supports single-process execution. Enterprise adds distributed routing and transaction coordination (built on open-source Seata and DTM), with sagas and TCC settlement. Deployment options depend on the example and target. See the recorded runs for tested configurations. |
| Advantages | Concise: 0.80 of the original size, with the equivalence evidence above. |

<!-- facts:end -->

[py3dbp](https://github.com/enzoruiz/3dbinpacking) is a small open-source Python library that packs parcels into shipping crates (MIT). This directory holds its packing algorithm rewritten in S++, checked against the unmodified Python on 1,280 cases with 0 differences.

Oracle: enzoruiz/3dbinpacking (`py3dbp`), commit 31b9a40c78490da082bebde39a36e5327fb5191e, MIT licence
(`oracle/UPSTREAM-LICENSE`). Logistics: pack parcels into shipping crates (3D, six rotations, weight limit, pivots along the
three axes), optionally distributing parcels over several crates.

The oracle runs the unmodified upstream `Packer`, `Bin` and `Item` (`oracle/original.py`, Python 3).

| Unit | Upstream | S++ scenario | Cases | Compared fields | Differences |
|---|---|---|---:|---:|---:|
| Pack | `Packer.pack` (`pack_to_bin`, `put_item`, rotations, intersection, rounding, sorting, distribution) | `packParcels` | 1,280 | 49,646 (8,444 placements, 4,833 unfitted) | 0 |

A case is 1 to 3 crates and 1 to 12 parcels, decimals 0 to 3, `bigger_first` and `distribute_items` mixed, sizes with up to four
decimals (half-even ties such as 2.5 and 2031.25), duplicate sizes (stable sort), weight limits equal to the weight of the first few
parcels give or take 0.0004. Compared: for every crate in sorted order the placed parcels in order (name, x, y, z, rotation, read
after the whole run because parcels are shared between crates) and the unfitted parcels.

Mutation check: 41 hand mutants of the S++ (rotation table, overlap on each axis, bounds, first rotation only, weight limit, position
restore rules, pivots, rounding of sizes, weights and volumes, sort direction and ties, distribution, unfitted lists), all caught
(`tools/mutate.py`, result in `evidence/mutants.log`).

Compiler gaps found (minimal repros in `repro/`): an absent list inside a list element is null, not empty, in a `for`; an unset decimal
of a list element (and of `new Role()`) is null in arithmetic instead of 0. The difftest sends empty lists and zero decimals
for those fields; the S++ itself has no workaround lines (except `pack.pivot.x = 0;` etc., which `pack.pivot = new Spot()` would
replace once the second gap is fixed).

## Lines of code (tools/loc.py, same rule both sides, code lines only)

Upstream logic of the translated methods 117 lines (`main.py` 100, `auxiliary_methods.py` 17); S++ 78 logic lines (calculates and scenario)
plus 16 declaration lines (roles, contract).

## Run

Use Git, Python 3.10+ and JDK 25. Replace the example paths. Set `SDK_M2` to a Maven repository with the dependencies listed in [build-spp.sh](tools/build-spp.sh).

    export JAVA_HOME="/path/to/jdk-25"
    export PATH="$JAVA_HOME/bin:$PATH"
    export BASIC_CLI_JAR="/path/to/spp-basic-cli.jar"
    export SDK_M2="$HOME/.m2/repository"
    tools/fetch-upstream.sh && tools/build-spp.sh && tools/difftest.py && tools/mutate.py
    python3 tools/loc.py .scratch/upstream < tools/loc-slice.txt; python3 tools/loc.py --spp spp/packing.spp

`tools/loc.py` counts code lines (no blanks, comments, docstrings, imports or delimiter-only lines; a wrapped statement counts once)
by the same rule on both sides.

Checked with the S++ Basic command line built from spp-basic main at commit 5e34bb28 (2026-12-12): the comparison and the mutation check were re-run and gave the results above.
