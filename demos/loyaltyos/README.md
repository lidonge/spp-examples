# LoyaltyOS points ledger on S++

Upstream is [LoyaltyOS v1.9.3](https://github.com/jvillatox/loyaltyos/tree/v1.9.3), commit 1387117be3035df4ae0ff4b347d2cd4b34f50fa4. The pinned root license is MIT. Open Loyalty 3 was ruled out because its community license caps commercial use at 200 customers. OfferKit v0.2.1 uses an aggregate redemption balance and expires the full original earn. [Pinned LoyaltyOS license](https://github.com/jvillatox/loyaltyos/blob/v1.9.3/LICENSE) · [Open Loyalty 3 license](https://github.com/v13s/OpenLoyalty3/blob/master/LICENSE) · [OfferKit v0.2.1 ledger](https://github.com/offerkit/offerkit/blob/v0.2.1/packages/core/src/loyalty/index.ts)

| Unit | Behavior |
|---|---|
| Earn | Apply active purchase rules with inclusive dates and typed tier, channel and spend predicates. Stack multipliers, floor the result, then place points on hold or pay down debt before issuing a lot. |
| Redeem | Reject an insufficient balance. Otherwise consume the earliest-expiring lots first, then break ties by creation time and lot key. Lots without a deadline come last. |
| Expire | Sweep the remaining points from due lots, fill missing deadlines on live lots and handle inactivity expiry. The NONE mode leaves the account alone. |
| Reverse | Undo an earning or redemption. A settled earn uses its original lot first and can create debt. A held earn is removed from pending. A redemption reversal pays down debt before creating a lot. |

The oracle executes the unmodified upstream PointsService methods through Prisma 5.22.0 and an isolated PostgreSQL 16 container created from the pinned schema. The adapter seeds account, lot, rule and prior-ledger snapshots, then reads the committed account, lots and newly written entries. The case generator sends identical inputs to the generated S++ scenarios. It fixes the business clock to UTC midnight and normalizes database-generated IDs to fixture lot keys.

The S++ scenarios plan movements and invoke one quantum service inside a transaction. Every position has a lower and upper bound. The Java runner seeds the H2 quantum journal and reads the closing positions from that journal. It checks point conservation and the invariant that positive debt and spendable points cannot coexist. It compares ledger entry fields returned by the scenarios with rows persisted by the original.

## Run

Use Node.js 20, Docker, Python 3 and JDK 25. The S++ Community CLI used here was built from spp-basic main at e4b3928eb923feb317ad82c5663f042683c4efe5 with the Maven profile and modules below.

    mvn -T 4 -Pbasic -pl sdk-tools/basic-cli -am -DskipTests package

From this demo directory, point BASIC_CLI_JAR at that build and SDK_M2 at a Maven repository with the dependencies listed in tools/build-spp.sh (default ~/.m2/repository).

    export BASIC_CLI_JAR=/path/to/spp-basic-cli.jar
    export SDK_M2="$HOME/.m2/repository"
    tools/fetch-upstream.sh
    tools/test-spp.sh
    oracle/cases.py all > .scratch/cases.jsonl
    tools/run-oracle.sh .scratch/cases.jsonl .scratch/oracle.jsonl
    tools/difftest.py .scratch/cases.jsonl .scratch/oracle.jsonl
    tools/mutants.py .scratch/smoke.jsonl .scratch/smoke-oracle.jsonl
    tools/line-counts.py

Use one of earn, redeem, expire or reverse in place of all for a single unit. The smoke script calls tools/build-spp.sh and runs 24 cases per unit plus the upper-bound check. The oracle launcher removes its database container when it exits.

## Results

| Unit | Cases | Fields | Differences |
|---|---:|---:|---:|
| Earn | 1,200 | 40,512 | 0 |
| Redeem | 1,200 | 36,804 | 0 |
| Expire | 1,200 | 38,868 | 0 |
| Reverse | 1,200 | 37,200 | 0 |
| **Total** | **4,800** | **153,384** | **0** |

The 96-case smoke grid detected all four built-in S++ mutants. Ignoring the tier predicate produced 55 differences. Breaking deadline ties by newer creation time produced 10. Excluding the expiry cutoff instant produced 35. Ignoring original-lot priority for a refund produced 5. On the full grid, rejecting a redemption equal to the available balance produced 1,471 field differences. The upper-bound test rejects a redemption into a full destination and preserves all opening quantum positions.

| Source | Selected definitions | Whole file |
|---|---:|---:|
| packages/core/src/service.ts | 458 | 765 |
| packages/core/src/repository.ts | 60 | 186 |
| packages/core/src/rules.ts | 55 | 60 |
| packages/core/src/expiry.ts | 12 | 13 |
| packages/core/src/ledger.ts | 15 | 85 |
| **Original total** | **600** | **1,109** |
| **spp/loyalty.spp** | | **273** |

The counter excludes blank and comment-only lines and lists each counted upstream definition. Selected upstream methods retain branches outside the fixture scope.

## Scope and compiler findings

The slice starts at one existing account with typed purchase metadata and binary-exact fixture multipliers. Tier assignment and segmentation, the generic JSON predicate surface, held-point settlement, scheduled sweeps across multiple accounts, adjustment and coalition transactions, and concurrent request claims are outside the comparison. Replay and claim state come from fixture snapshots. The generated application persists quantity movements through its quantum journal. Idempotency rows, audit prose and expiry notifications belong to the surrounding application.

The S++ Community CLI at that build rejects a numeric separator in a constant declaration. In the checked domain, replacing the bound declaration with `const int POSITION_LIMIT = 2_000_000_000;` produces `loyalty: incompatible literal for constant POSITION_LIMIT`. The declaration with `2000000000` compiles. The slice uses the plain literal.

## Sources, evidence and license

| What | Where |
| --- | --- |
| S++ source | [`spp/`](spp/) with the application and physical bindings in [`app/`](app/) |
| Rule cards the S++ was written from | [`specs/`](specs/) |
| Case generator and the driver that runs the original code | [`oracle/`](oracle/) |
| Comparison, mutation check and line counts as recorded | [`evidence/`](evidence/) |
| Scripts | [`tools/`](tools/) |

LoyaltyOS (https://github.com/jvillatox/loyaltyos) is licensed under the MIT License, and so is this translation. The original source is not copied into this repository: `tools/fetch-upstream.sh` downloads it at the pinned tag `v1.9.3`, commit `1387117be3035df4ae0ff4b347d2cd4b34f50fa4` and checks the pin and the license text. The upstream license is in [`LICENSE`](LICENSE); attribution is in [`NOTICE`](NOTICE). The case grid is generated deterministically by `oracle/cases.py` on every run, so it is not stored. The line counts use the rule in `tools/line-counts.py` (blank and comment-only lines excluded, original side limited to the selected definitions); it is an earlier and simpler rule than the layout-neutral counter of the other demos, so the ratios are not directly comparable with theirs. The comparison covers the synthetic grid. It is evidence, not a proof of equivalence.
