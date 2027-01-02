# Cbox Tax VAT rules on S++

<!-- facts:begin (generated from demos/facts.json by tools/demo_facts.py; do not edit) -->

**S++ at a glance**

| | |
| --- | --- |
| Original | Cbox Tax (cboxdk/laravel-tax v0.25.2), PHP, MIT. 434 lines in scope (layout-neutral). |
| S++ lines | 145 effective lines: 50 declarations, 95 logic. S++ is 0.33 of the original. Counted by one layout-neutral rule on both sides (tools/loc.py): code lines only, no blanks, comments or imports, a wrapped statement counts once. The original side is logic only, its data declarations are not counted, while the S++ total includes declarations. |
| Equivalence | 3,840 cases, 61,698 compared fields, 0 differences against the original PHP. |
| Performance | PostgreSQL throughput has not been published for this example. |
| Deployment | S++ Community supports single-process execution. Enterprise adds distributed routing and transaction coordination (built on open-source Seata and DTM), with sagas and TCC settlement. Deployment options depend on the example and target. See the recorded runs for tested configurations. |
| Advantages | Concise: 0.33 of the original size, with the equivalence evidence above. |

<!-- facts:end -->

The oracle is Cbox Tax (cboxdk/laravel-tax) v0.25.2, commit
dd8f550953314a0bf953db2a7fc53d09f49930b4. The pinned root license is MIT.
Cbox covers EU VAT sourcing, rate bands, customer treatments and invoice
rounding within one engine. The Medusa default tax provider documents basic
region-driven tax calculation. [Cbox release](https://github.com/cboxdk/laravel-tax/tree/v0.25.2) ·
[Pinned license](https://github.com/cboxdk/laravel-tax/blob/dd8f550953314a0bf953db2a7fc53d09f49930b4/LICENSE) ·
[Medusa tax provider](https://docs.medusajs.com/resources/commerce-modules/tax/tax-provider)

| Unit | Behaviour |
|---|---|
| Supply | Mainland EU place of supply, OSS origin relief, reverse-charge services, intra-Community goods, standard/reduced/zero/exempt bands, and dated customer certificates |
| Split | Signed EUR cents, inclusive and exclusive pricing, partially taxable amounts, and HALF_UP ties |
| Invoice | Domestic consumer invoices of 1–8 lines with mixed pricing and rate bands, line or invoice rounding, credits, and deterministic signed cent allocation |

The oracle calls the original PHP calculator and its order entry point, with a
small adapter to the original split trait. Both implementations receive the
same fixed rate book for DE, DK, FR and NL. It includes representative standard
and book rates and synthetic zero/exempt scenarios. A missing rate rejects the
single-supply assessment and is compared as an explicit outcome. Certificates
are already verified inputs. This slice has a complete invoice rate book and
works with national jurisdictions, ordinary dispatch, signed EUR amounts and
plain percentage rates. The invoice adapter supplies the rank of the upstream
encoded line key; S++ uses that rank only to break equal-remainder ties.

S++ uses semantic enums, Date facts, bounded cent inputs, read-only scenarios,
filtered sums and exact integer numerators for invoice rounding. Each nonzero
rate group sums its numerators and whole cents once, then allocates the signed
residual among its lines. The comparison
also checks that net plus tax equals gross, that document totals match the
lines, and that rounding preserves the quoted gross or net. Cbox's
certificate override keeps the original net and replaces gross with net.

## Run

Requirements: JDK 25, Python 3.10 or newer, curl, and the S++ Community CLI jar built from spp-basic main
e4b3928eb923feb317ad82c5663f042683c4efe5. The recorded results were produced with that build:

    export BASIC_CLI_JAR=/path/to/spp-basic-cli.jar
    tools/fetch-upstream.sh
    tools/build-spp.sh
    tools/test-spp.sh
    tools/difftest.py
    tools/mutate.py
    tools/loc.py .scratch/upstream < tools/loc-slice.txt

Set SDK_M2 (default ~/.m2/repository) to a Maven cache containing the dependencies listed in
[build-spp.sh](tools/build-spp.sh) to use a different cache. The fetch script
installs locked oracle dependencies and defaults to checksummed PHP 8.4 and
Composer downloads for Linux x86-64. PHP_BIN and COMPOSER_PHAR can point to
existing installations. The seeded grid is generated on each run.

## Results

| Unit | Cases | Compared fields | Differences | Amount invariant failures |
|---|---:|---:|---:|---:|
| Supply | 1,280 | 8,834 | 0 | 0 |
| Split | 1,280 | 3,840 | 0 | 0 |
| Invoice | 1,280 | 49,024 | 0 | 0 |
| Total | 3,840 | 61,698 | 0 | 0 |

All three compiled hand mutants were caught. Rounding the tax instead of the
net on an inclusive split caused 30 field differences. Swapping the qualifying
OSS status caused 954. Reversing the invoice tie-break caused 328.

## Size

Counted by one layout-neutral rule for both sides ([`tools/loc.py`](tools/loc.py): code lines only, comments, imports and delimiter-only lines not counted, a wrapped statement counts once). The original side is the PHP definitions listed in [`tools/loc-slice.txt`](tools/loc-slice.txt), logic only; its data declarations are not counted. The S++ is 50 declaration lines and 95 logic lines (145 in total). **S++ logic is 95 lines against 434 for the original (0.22).** See [`evidence/loc.txt`](evidence/loc.txt). Command: `tools/loc.py .scratch/upstream < tools/loc-slice.txt` and `tools/loc.py --spp spp/tax.spp`.

Remaining upstream features include live and historical rate registers, special
territories, import schemes, delivery apportionment, authority breakdowns and
invoice text. The comparison covers the three specified numeric and semantic
interfaces. The S++ Community CLI compiled and ran the slice unmodified.

## Sources, evidence and license

| What | Where |
| --- | --- |
| S++ source and APP declaration | [`spp/tax.spp`](spp/tax.spp), [`spp/tax.app`](spp/tax.app) |
| Rule cards the S++ was written from | [`specs/`](specs/) |
| Case generator and the driver that runs the original code | [`oracle/`](oracle/) |
| Comparison, mutation check and line counts as recorded | [`evidence/`](evidence/) |
| Scripts | [`tools/`](tools/) |

Cbox Tax (https://github.com/cboxdk/laravel-tax) is licensed under the MIT License, and so is this translation. The original source is not copied into this repository: `tools/fetch-upstream.sh` downloads it at the pinned tag `v0.25.2`, commit `dd8f550953314a0bf953db2a7fc53d09f49930b4` and checks the pin and the license text. The upstream license is in [`LICENSE`](LICENSE); attribution is in [`NOTICE`](NOTICE). The case grid is generated deterministically by `oracle/cases.py` on every run, so it is not stored. The line counts use the same layout-neutral rule as the other demos (`tools/loc.py`). The comparison covers the synthetic grid. It is evidence, not a proof of equivalence.
