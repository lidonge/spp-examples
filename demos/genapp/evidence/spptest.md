# GENAPP Basic functional test results

All 746 archived operations (714 independent cases and the 32 steps of the four lifecycles)
were replayed through the generated S++ services. Before any suite was written, the replay was
compared with the archived difftest reports. For every case the candidate observation (COMMAREA
SHA-256, database SHA-256, return code, abend and row counts) had to equal the archived `spp`
fingerprint, and all 746 fingerprints matched. The COBOL oracle was not run again.

The export turns the 3,823 scenario calls recorded during that replay into native tests. Each
call becomes a typed `request`, `expect accepted;` and one `expect reply.<participant>.<field>`
line for every output the scenario produced. The expected values are the S++ outputs of the
fingerprint-checked replay, so the archived oracle digests guard the enclosing case and the
snapshot values guard each decision inside it. The suites run through the stock Basic
`spp test --functional` command. The generated services and the functional runner are unmodified,
and no business `.spp` file was touched. The only test-side addition is an empty local APP scope
declaring the technical request and reply headers, staged into a throwaway project by
[run-spptest.sh](../tests/run-spptest.sh).

**842 native tests passed**, with 0 failures and 0 skips, across 34 files. A native test is
one case, or one part of up to 12 scenario calls when a case is longer, for example the
36-counter statistics refresh. All 41 S++ scenarios of the translation are called by at least one
test. A deliberately wrong expected value in a scratch copy failed with the S++ file and line and
the scenario trace, so the suites do detect regressions.

Pinned tools: JDK Temurin 25.0.5.1, Basic CLI 1.0-SNAPSHOT built from the Basic `main` branch at
commit `2e1914a2b5d33714f170947a755014d3ddb0c2cb`, jar SHA-256
`542933f16b3f623ea73c14ae2dcaf9c84ecde69f0a363e920f7954be31fde619`, H2 2.2.224. The jar was built
with `-Dmaven.test.skip=true` because at that commit one compiler-module test class does not
compile on its own (`StatementRoleBindingTest` needs the generator module on its class path).

| Program or lifecycle | Archived cases | Scenario calls | Files | Native pass | Native fail | Native skip |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| LGACUS01 | 32 | 116 | 1 | 32 | 0 | 0 |
| LGAPOL01 | 29 | 106 | 1 | 29 | 0 | 0 |
| LGASTAT1 | 32 | 32 | 1 | 32 | 0 | 0 |
| LGDPOL01 | 30 | 84 | 1 | 30 | 0 | 0 |
| LGICUS01 | 77 | 223 | 3 | 77 | 0 | 0 |
| LGICVS01 | 32 | 64 | 1 | 32 | 0 | 0 |
| LGIPOL01 | 28 | 55 | 1 | 28 | 0 | 0 |
| LGIPVS01 | 32 | 32 | 1 | 32 | 0 | 0 |
| LGSETUP | 32 | 32 | 1 | 32 | 0 | 0 |
| LGSTSQ | 32 | 32 | 1 | 32 | 0 | 0 |
| LGTESTC1 | 42 | 264 | 2 | 42 | 0 | 0 |
| LGTESTP1 | 42 | 227 | 2 | 42 | 0 | 0 |
| LGTESTP2 | 42 | 228 | 2 | 42 | 0 | 0 |
| LGTESTP3 | 42 | 227 | 2 | 42 | 0 | 0 |
| LGTESTP4 | 42 | 199 | 2 | 42 | 0 | 0 |
| LGUCDB01 | 30 | 145 | 1 | 30 | 0 | 0 |
| LGUCUS01 | 32 | 176 | 1 | 32 | 0 | 0 |
| LGUCVS01 | 26 | 51 | 1 | 26 | 0 | 0 |
| LGUPOL01 | 28 | 80 | 1 | 28 | 0 | 0 |
| LGWEBST5 | 32 | 1312 | 4 | 128 | 0 | 0 |
| commercial-lifecycle | 8 | 39 | 1 | 8 | 0 | 0 |
| endowment-lifecycle | 8 | 38 | 1 | 8 | 0 | 0 |
| house-lifecycle | 8 | 38 | 1 | 8 | 0 | 0 |
| motor-lifecycle | 8 | 23 | 1 | 8 | 0 | 0 |
| **Total** | **746** | **3823** | **34** | **842** | **0** | **0** |

Per-program counts come from running each program's files on their own with
[report_spptest.py](../tests/tools/report_spptest.py). A run of the whole suite at once gave the
same total.

## What the suites cover

The S++ side of GENAPP is a set of pure decision scenarios: entry and length checks, return-code
mapping, menu action and message selection, store-result classification, key decoding, and the
statistics and monitor arithmetic. The Java adapters in [runner/](../runner/) read and write the
fixed 32,500-byte COMMAREA, H2 tables and simulated VSAM files and call these scenarios, so the
native suites test the decisions, not the byte layouts.

The original difftest remains the evidence for COMMAREA bytes, table and VSAM row contents, CICS
abend codes, the screen message text rendered by the adapters, and the COBOL oracle comparison
itself. Each of the 746 archived operations has at least one native test, and none was omitted.
