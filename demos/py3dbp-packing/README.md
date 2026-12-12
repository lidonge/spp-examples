# py3dbp 3D bin packing on S++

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

Upstream logic of the translated methods 117 lines (`main.py` 100, `auxiliary_methods.py` 17); S++ 91 logic lines (calculates and scenario)
plus 18 declaration lines (roles, contract).

## Run

    export BASIC_CLI_JAR=<fresh Basic CLI> SDK_M2=<Maven cache>   # JDK 25
    tools/fetch-upstream.sh && tools/build-spp.sh && tools/difftest.py && tools/mutate.py
    python3 tools/loc.py .scratch/upstream < tools/loc-slice.txt; python3 tools/loc.py --spp spp/packing.spp

`tools/loc.py` counts code lines (no blanks, comments, docstrings, imports or delimiter-only lines; a wrapped statement counts once)
by the same rule on both sides.

Checked with the S++ Basic command line built from spp-basic main at commit 5e34bb28 (2026-12-12): the comparison and the mutation check were re-run and gave the results above.
