# ClaimPilot rating, endorsement and claim rules on S++

<!-- facts:begin (generated from demos/facts.json by tools/demo_facts.py; do not edit) -->

**S++ at a glance**

| | |
| --- | --- |
| Original | ClaimPilot (dkunall/claimpilot), Java, MIT. 267 lines in scope (layout-neutral). |
| S++ lines | 246 effective lines: 92 declarations, 154 logic. S++ is 0.92 of the original. Counted by one layout-neutral rule on both sides (tools/loc.py): code lines only, no blanks, comments or imports, a wrapped statement counts once. The original side is logic only, its data declarations are not counted, while the S++ total includes declarations. |
| Equivalence | 4,320 cases, 62,803 compared fields, 0 differences against the original Java. |
| Performance | PostgreSQL throughput has not been published for this example. |
| Deployment | S++ Community supports single-process execution. Enterprise adds distributed routing and transaction coordination (built on open-source Seata and DTM), with sagas and TCC settlement. Supported operations can use QService hosted push groups. Deployment options depend on the example and target. See the recorded runs for tested configurations. |
| Advantages | Conserved value is guaranteed by the language: a quantum transfer cannot create or lose value. Concise: 0.92 of the original size, with the equivalence evidence above. |

<!-- facts:end -->

Upstream is `dkunall/claimpilot` at commit `384ae7bdab4ce1251df3a123f4bac10ed1aba81b`. The pin has an MIT root license. [Pinned source and license](https://github.com/dkunall/claimpilot/tree/384ae7bdab4ce1251df3a123f4bac10ed1aba81b)

- **Rating** prices the seeded health and motor products. It covers inclusive band selection, ordered factors, the motor no-claim discount, rider loadings, the minimum, tax and the ordered premium breakdown. It compares stable breakdown identifiers and running amounts. ClaimPilot's display descriptions remain upstream.
- **Endorsement** plans sum-insured changes and cancellations over current bitemporal policy versions. It compares closure keys, inserted segment timing and pricing fields, product version, reason, endorsement reference and premium delta. The fixture supplies per-version quotes at the original `Reprice` port. The planner rounds the signed change once after summing all affected whole seconds over a 365-day year.
- **Claim** covers the deductible and limit, ordered triage decisions, straight-through or manual approval, and successful, declined and repeated payouts. The original driver calls `Triage.decide`, the `Claim` state transitions and `ClaimService.settle` with in-memory repositories and a simulated gateway. The S++ scenarios transfer funds from available capacity to reserve and from reserve to paid in bounded quantum updates. The comparison reads balances from the JDBC quantum journal. A stale attempt to pay a second time was rejected with `QUANTUM_BOUND_REJECTED`, preserving all three balances.

The seam ends at the policy plan and claim ledger. Claim recovery, other endorsement patch fields, full coverage snapshot comparison, approval authority configuration, production integrations, display localization and database concurrency are outside the slice.

## Run

Use JDK 25, Maven, Python 3.10+ and the S++ Community CLI built from spp-basic `main` at `5e34bb28`. The build scripts read dependencies from `~/.m2/repository`; override with `SDK_M2` (S++ side) and `ORACLE_M2` (oracle build).

```sh
export BASIC_CLI_JAR=/path/to/spp-basic-cli.jar
tools/fetch-upstream.sh
tools/build-oracle.sh
for unit in rating endorsement claim; do
    tools/build-spp.sh "$unit"
    tools/test-spp.sh "$unit"
    tools/difftest.py "$unit"
done
tools/difftest.py claim --check-bounds
tools/mutants.py
tools/loc.py .scratch/upstream < tools/loc-slice.txt
```

`oracle/cases.py` generates 1,440 deterministic cases per unit. The two runtimes consume equivalent input from the same fixture. The comparison checks scalar fields and ordered array contents and lengths. `specs/` contains the rule cards. The 22 upstream tests in `RatingEngineTest`, `EndorsementPlanTest`, `TriageTest` and `ClaimStatusTest` passed.

## Results

| Unit | Cases | Compared fields | Differences |
|---|---:|---:|---:|
| Rating | 1,440 | 19,166 | 0 |
| Endorsement | 1,440 | 25,004 | 0 |
| Claim | 1,440 | 18,633 | 0 |
| **Total** | **4,320** | **62,803** | **0** |

## Size

Counted by one layout-neutral rule for both sides ([`tools/loc.py`](tools/loc.py): code lines only, comments, imports and delimiter-only lines not counted, a wrapped statement counts once). The original side is the Java definitions listed in [`tools/loc-slice.txt`](tools/loc-slice.txt), logic only; its data declarations are not counted. The S++ is 92 declaration lines and 154 logic lines (246 in total). **S++ logic is 154 lines against 267 for the original (0.58).** The first version was 275 lines; named constants used once, the no-claim discount table (now one conditional expression) and a duplicate segment type were removed, then the payout outcome became one conditional expression, the triage status is assigned once and the endorsement delta is rounded in one expression, with the same results on all 4,320 cases. See [`evidence/loc.txt`](evidence/loc.txt). Command: `tools/loc.py .scratch/upstream < tools/loc-slice.txt` and `tools/loc.py --spp spp/*.spp`.

The original definitions come from `product/domain/rating`, `product/domain/{Band,BandTable}`, `policy/domain/{EndorsementPlan,EndorsementChange,PolicyVersion}`, `claim/domain/{Triage,Claim,ClaimStatus}`, `claim/application/ClaimService` and `payment/application/PaymentService` of the pinned tree.

All three compiled hand mutants were caught on the first 120 cases of their unit.

| Mutant | Differing cases | Differing fields |
|---|---:|---:|
| Ignore the product minimum | 23 | 184 |
| Prorate from the original segment start | 54 | 97 |
| Ignore the deductible | 69 | 334 |

## Compiler issue

The S++ Community CLI accepts the syntax of the following file but fails during `generate` with `probe: incompatible literal for constant DIGITS`. Changing the literal to `1000000` generates successfully.

```spp
domain probe;
const int DIGITS = 1_000_000;
Contract Number { int value; }
atomic calculate assignValue(Number) { number.value = DIGITS; }
readonly Scenario runProbe(Number) { assignValue; }
```

## Sources, evidence and license

| What | Where |
| --- | --- |
| S++ source | [`spp/`](spp/) with the application and physical bindings in [`app/`](app/) |
| Rule cards the S++ was written from | [`specs/`](specs/) |
| Case generator and the driver that runs the original code | [`oracle/`](oracle/) |
| Comparison, mutation check and line counts as recorded | [`evidence/`](evidence/) |
| Scripts | [`tools/`](tools/) |

ClaimPilot (https://github.com/dkunall/claimpilot) is licensed under the MIT License, and so is this translation. The original source is not copied into this repository: `tools/fetch-upstream.sh` downloads it at the pinned commit `384ae7bdab4ce1251df3a123f4bac10ed1aba81b` and checks the pin and the license text. The upstream license is in [`LICENSE`](LICENSE); attribution is in [`NOTICE`](NOTICE). The case grid is generated deterministically by `oracle/cases.py` on every run, so it is not stored. The line counts use the same layout-neutral rule as the other demos (`tools/loc.py`). The comparison covers the synthetic grid. It is evidence, not a proof of equivalence.
