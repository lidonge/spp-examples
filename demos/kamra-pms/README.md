# Kamra PMS hotel core on S++

The oracle uses [Kamra PMS v2.8.9](https://github.com/Kamra-PMS/kamra-pms/releases/tag/v2.8.9), commit `3e6c39c3757b67393ff9447178771ad81354f281`, with [Apache-2.0 at that pin](https://github.com/Kamra-PMS/kamra-pms/blob/3e6c39c3757b67393ff9447178771ad81354f281/license.txt). The rewrite covers the hotel stay from availability and quote through cancellation or folio accounting.

| Unit | Comparison scope |
|---|---|
| Inventory | A single room type with zero overbooking allowance. Live assigned and unassigned stays, out-of-sale rooms, outstanding group holds, same-day stays and different remaining capacity on different nights. |
| Pricing | Overnight accommodation, nightly season adjustments, the agreed-rate override and the percentage, amount or absolute plan that applies to the whole stay. The property uses tax-exclusive rates and has no room tax configured for this unit. |
| Cancellation | Pre-tax estimates from non-refundable seasons, tiers and the fallback window. The first-night basis uses the locked rate. The fee's PHY numeric adapter performs multiplication and division in binary64, then rounds the exact binary result to cents with ties to even, as Python does. Both systems return 0.56 for 50% of 1.13. |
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
tools/line-counts.py
```

The S++ Community CLI was built from spp-basic main `e4b3928eb923feb317ad82c5663f042683c4efe5`. Set `SDK_M2` (default `~/.m2/repository`) to the Maven repository that holds the dependencies listed in `tools/build-spp.sh`. The shell build combines the S++ declarations in `parts/` and implementations in `spp/` with `app/`. The difftest compares named values and array lengths with exact decimal equality. Case generation is deterministic. `--count` controls seeded cases per unit. Cancellation also runs 46 fixed cases covering exact and near half-cents, fractional percentages and operation order. Mutation checks use separately generated source trees and count only differences produced by executable mutants.

## Results

| Unit | Cases | Compared fields | Differences | S++ lines | Original definition lines |
|---|---:|---:|---:|---:|---:|
| Inventory | 1,200 | 18,664 | 0 | 52 | 577 |
| Pricing | 1,200 | 15,582 | 0 | 51 | 542 |
| Cancellation | 1,246 | 8,722 | 0 | 61 | 176 |
| Folio | 1,200 | 19,520 | 0 | 64 | 39 |
| **Total** | **4,846** | **62,488** | **0** | **228** | **1,334** |

The inventory oracle accepted 243 requests and refused 957. In 366 refusals, at least one room had already been saved and the transaction restored all of them to `Requested`. On the expanded grid, the prior commit differed on eight cancellation fees. The original 4,800 seeded inputs are retained. S++ stays at 228 lines. The added inventory definitions bring the selected Python total from 825 to 1,334. The PHY binding adds 3 lines and its Java fee adapter adds 18 nonblank, non-comment lines.

The counts exclude blank and comment-only lines. S++ includes declarations and implementation, including the bounded journal movements. Python counts include docstrings and the full selected definitions. For example, the denominator includes the full `quote` definition, whose ancillary branches are outside the tested seam. `tools/line-counts.py` reads the definitions listed in `oracle/original.py`.

| Original file | Selected definitions | Whole file |
|---|---:|---:|
| `kamra/siu/availability.py` | 103 | 548 |
| `kamra/pricing.py` | 603 | 1,387 |
| `kamra/api.py` | 150 | 9,171 |
| `kamra/booking_requests.py` | 75 | 235 |
| `kamra/kamra/doctype/reservation/reservation.py` | 282 | 1,435 |
| `kamra/reservation_state.py` | 35 | 158 |
| `kamra/folio.py` | 69 | 2,150 |
| `kamra/ledger.py` | 17 | 2,346 |
| **Total** | **1,334** | **17,430** |

All six compiled mutants were caught. Moving only one room changed 70 inventory cases (230 fields). Reducing the non-refundable percentage to 99 changed 172 cancellation cases (344 fields). Counting departure as occupied changed 602 cases, reversing the percentage plan changed 237, making the free cancellation boundary inclusive changed 54, and dropping the closed-folio adjustment changed 155. A separate folio bound case verified rollback of a posting above the configured monetary limit.

The S++ Community CLI rejected digit separators in numeric constants even though the cheat sheet permits them. A file containing `domain repro;` and `const long BAD = 1_000_000;` produced `repro: incompatible literal for constant BAD` under `check --source`. Plain digits compiled. The demo uses the unmodified compiler.

## Sources, evidence and license

| What | Where |
| --- | --- |
| S++ source | [`spp/`](spp/) with the application and physical bindings in [`app/`](app/) |
| Rule cards the S++ was written from | [`specs/`](specs/) |
| Case generator and the driver that runs the original code | [`oracle/`](oracle/) |
| Comparison, mutation check and line counts as recorded | [`evidence/`](evidence/) |
| Scripts | [`tools/`](tools/) |

Kamra PMS (https://github.com/Kamra-PMS/kamra-pms) is licensed under the Apache License 2.0, and so is this translation. The original source is not copied into this repository: `tools/fetch-upstream.sh` downloads it at the pinned tag `v2.8.9`, commit `3e6c39c3757b67393ff9447178771ad81354f281` and checks the pin and the license text. The upstream license is in [`LICENSE`](LICENSE); attribution is in [`NOTICE`](NOTICE). The case grid is generated deterministically by `oracle/cases.py` on every run, so it is not stored. The line counts use the rule in `tools/line-counts.py` (blank and comment-only lines excluded, original side limited to the selected definitions); it is an earlier and simpler rule than the layout-neutral counter of the other demos, so the ratios are not directly comparable with theirs. The comparison covers the synthetic grid. It is evidence, not a proof of equivalence.
