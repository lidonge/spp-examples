# Kamra PMS hotel core on S++

<!-- facts:begin (generated from demos/facts.json by tools/demo_facts.py; do not edit) -->

**S++ at a glance**

| | |
| --- | --- |
| Original | Kamra PMS v2.8.9, Python, Apache-2.0. 703 lines in scope (layout-neutral). |
| S++ lines | 184 effective lines: 81 declarations, 103 logic. S++ is 0.26 of the original. Counted by one layout-neutral rule on both sides (tools/loc.py): code lines only, no blanks, comments or imports, a wrapped statement counts once. The original side is logic only, its data declarations are not counted, while the S++ total includes declarations. |
| Equivalence | 4,846 cases, 62,488 compared fields, 0 unexplained differences against the original Python (8 cancellation fees classified: the original rounds a decimal wrongly). |
| Performance | PostgreSQL throughput has not been published for this example. |
| Deployment | S++ Community supports single-process execution. Enterprise adds distributed routing and transaction coordination (built on open-source Seata and DTM), with sagas and TCC settlement. Supported operations can use QService hosted push groups. Deployment options depend on the example and target. See the recorded runs for tested configurations. |
| Advantages | Conserved value is guaranteed by the language: a quantum transfer cannot create or lose value. Concise: 0.26 of the original size, with the equivalence evidence above. |

<!-- facts:end -->

The oracle uses [Kamra PMS v2.8.9](https://github.com/Kamra-PMS/kamra-pms/releases/tag/v2.8.9), commit `3e6c39c3757b67393ff9447178771ad81354f281`, with [Apache-2.0 at that pin](https://github.com/Kamra-PMS/kamra-pms/blob/3e6c39c3757b67393ff9447178771ad81354f281/license.txt). The rewrite covers the hotel stay from availability and quote through cancellation or folio accounting.

| Unit | Comparison scope |
|---|---|
| Inventory | A single room type with zero overbooking allowance. Live assigned and unassigned stays, out-of-sale rooms, outstanding group holds, same-day stays and different remaining capacity on different nights. |
| Pricing | Cancellation | Pre-tax estimates from non-refundable seasons, tiers and the fallback window. The first-night basis uses the locked rate. A tier fee is a percentage of the stay total. Kamra computes it in floating point and rounds the binary result, so a half-cent product such as 50% of 1.13 gives 0.56 instead of 0.57; the S++ uses exact decimal arithmetic, rounded half up to cents (classified departure D1, below). |
| Folio | Guest charges and credits, line tax, payments and refunds, signed balance, and open or closed rounding in a two-decimal currency. |

`oracle/original.py` executes unmodified pinned Python definitions. It imports the upstream booking, reservation, availability, pricing and folio modules. Selected API and ledger functions execute from their pinned AST nodes. Pricing receives the applicable season per night, and Kamra runs its selectors against the corresponding rows.

For inventory, each requested room starts as a `Requested` reservation. Kamra's `accept_booking_request` selects a room and changes the status to `Confirmed`. The Frappe storage fixture runs the original `Reservation.validate` and `on_update` hooks around the SQLite write. All requests for a stay share a transaction. An upstream `InventoryRefused` rolls back earlier saves in that batch. The oracle calls `unsold_by_night` before and after the transaction. The closing free count comes from the persisted reservations, and the committed count is in-service capacity minus closing free. The fixture supplies the opening physical-room cap, nightly out-of-sale counts and group holds. The room and overlap queries run Kamra's SQL with SQLite date and parameter syntax.

Inventory uses an atomic quantum transfer from free to committed on every requested night with both positions bounded by that date's capacity. Folio uses signed, bounded quantum transfers between the balance and charge and payment pools. The S++ runner reads resulting values from the H2 quantum journal and checks conservation. The separate stale-inventory test gives the second night a depleted locked position and verifies that the transaction leaves both nights' balances intact.

Room assignment preferences, property and villa competition, concurrent database locks, currency localization, ancillary quote components, cancellation effects and display labels, and payment processor and invoice lifecycle are outside the comparison. The cancellation scenario returns semantic fee bases and numeric tiers where Kamra also returns display text.

## Run

```sh
export BASIC_CLI_JAR=/path/to/spp-basic-cli.jar
tools/fetch-upstream.sh
tools/build-spp.sh
tools/test-spp.sh
tools/difftest.py all
tools/mutants.py
tools/loc.py .scratch/upstream < tools/loc-slice.txt
```

The S++ Community CLI was built from spp-basic main `e4b3928eb923feb317ad82c5663f042683c4efe5`. Set `SDK_M2` (default `~/.m2/repository`) to the Maven repository that holds the dependencies listed in `tools/build-spp.sh`. The shell build combines the S++ declarations in `parts/` and implementations in `spp/` with `app/`. The difftest compares named values and array lengths with exact decimal equality. Case generation is deterministic. `--count` controls seeded cases per unit. Cancellation also runs 46 fixed cases covering exact and near half-cents, fractional percentages and operation order. Mutation checks use separately generated source trees and count only differences produced by executable mutants.

## Results

| Unit | Cases | Compared fields | Differences |
|---|---:|---:|---:|
| Inventory | 1,200 | 18,664 | 0 |
| Pricing | 1,200 | 15,582 | 0 |
| Cancellation | 1,246 | 8,722 | 0 (8 classified departures D1) |
| Folio | 1,200 | 19,520 | 0 |
| **Total** | **4,846** | **62,488** | **0** (8 classified) |

The inventory oracle accepted 243 requests and refused 957. In 366 refusals, at least one room had already been saved and the transaction restored all of them to `Requested`. The original 4,800 seeded inputs are retained.

**Classified departure D1: floating point money in the original.** Kamra's `percent_fee` is `round(float(amount) * float(pct) / 100.0, 2)`. A product that is exactly half a cent in decimal is stored in binary64 a hair below or above the tie, so the result depends on representation error (0.565 is stored below the tie and rounds to 0.56). Deterministic decimal arithmetic is the S++ design, so the S++ keeps the exact value and there is no numeric adapter or other handwritten Java. Eight of the 1,246 cancellation cases are affected, all in the fixed half-cent cases; the oracle computes the same formula in exact decimal next to the original result (`exactFee`), and the S++ equals it in every case. Everything else, including the other 1,238 cancellation cases, matches the original exactly.

| Case | Stay total | Percent | Original | Exact decimal and S++ |
|---|---:|---:|---:|---:|
| 1207 | 0.03 | 50 | 0.01 | 0.02 |
| 1212 | 0.25 | 50 | 0.12 | 0.13 |
| 1222 | 1.13 | 50 | 0.56 | 0.57 |
| 1227 | 1.15 | 50 | 0.57 | 0.58 |
| 1232 | 5.35 | 50 | 2.67 | 2.68 |
| 1241 | 175.00 | 0.1 | 0.17 | 0.18 |
| 1244 | 65.00 | 1.1 | 0.71 | 0.72 |
| 1245 | 70.00 | 17.35 | 12.14 | 12.15 |

The list is printed by `tools/difftest.py cancellation` and recorded in [`evidence/difftest.txt`](evidence/difftest.txt).

## Size

Counted by one layout-neutral rule for both sides ([`tools/loc.py`](tools/loc.py): code lines only, comments, imports and delimiter-only lines not counted, a wrapped statement counts once). The original side is the Python definitions listed in [`tools/loc-slice.txt`](tools/loc-slice.txt), logic only; its data declarations are not counted. The S++ is 81 declaration lines and 103 logic lines (184 in total). **S++ logic is 103 lines against 703 for the original (0.15).** See [`evidence/loc.txt`](evidence/loc.txt). Command: `tools/loc.py .scratch/upstream < tools/loc-slice.txt` and `tools/loc.py --spp parts/*.spp spp/*.spp`.

All six compiled mutants were caught. Moving only one room changed 70 inventory cases (230 fields). Reducing the non-refundable percentage to 99 changed 172 cancellation cases (344 fields). Counting departure as occupied changed 602 cases, reversing the percentage plan changed 237, making the free cancellation boundary inclusive changed 54, and dropping the closed-folio adjustment changed 155. A separate folio bound case verified rollback of a posting above the configured monetary limit.

The S++ Community CLI rejected digit separators in numeric constants even though the cheat sheet permits them. A file containing `domain repro;` and `const long BAD = 1_000_000;` produced `repro: incompatible literal for constant BAD` under `check --source`. Plain digits compiled. The demo uses the unmodified compiler.

## Sources, evidence and license

|
| --- | --- |
| S++ source | [`spp/`](spp/) with the application and physical declarations in [`app/`](app/) |
| Rule cards the S++ was written from | [`specs/`](specs/) |
| Case generator and the driver that runs the original code | [`oracle/`](oracle/) |
| Comparison, mutation check and line counts as recorded | [`evidence/`](evidence/) |
| Scripts | [`tools/`](tools/) |

Kamra PMS (https://github.com/Kamra-PMS/kamra-pms) is licensed under the Apache License 2.0, and so is this translation. The original source is not copied into this repository: `tools/fetch-upstream.sh` downloads it at the pinned tag `v2.8.9`, commit `3e6c39c3757b67393ff9447178771ad81354f281` and checks the pin and the license text. The upstream license is in [`LICENSE`](LICENSE); attribution is in [`NOTICE`](NOTICE). The case grid is generated deterministically by `oracle/cases.py` on every run, so it is not stored. The line counts use the same layout-neutral rule as the other demos (`tools/loc.py`). The comparison covers the synthetic grid. It is evidence, not a proof of equivalence.
