# GENAPP native functional suites

[programs.json](programs.json) maps each converted program, and each of the four lifecycles, to its
S++ source, SPEC card, archived difftest report, case count and the scenarios its cases call.
[spptest](spptest/) holds the 34 `.spptest` files (842 tests). The
[verification report](../evidence/spptest.md) records the per-program result.

The suites are exported from the archived differential runs. Every scenario call made while the
S++ side replayed the 746 archived operations is written as a typed request with the outputs the
scenario produced as expected values. The replay is gated by the archived oracle fingerprints.

## Run

Use JDK 25, a Basic CLI jar with `spp test` support, Maven on PATH and a Maven cache that holds
the Basic artifacts. Set `BASIC_CLI_JAR` to an absolute path. For an offline cache set
`MAVEN_OPTS="-Dmaven.repo.local=/path/to/cache"`.

```sh
BASIC_CLI_JAR=/path/to/spp-basic-cli.jar tests/run-spptest.sh
```

The script copies `../spp` into a temporary directory, generates the Java project, adds a test
APP scope declaring the technical request and reply headers, adds the `.spptest` files and runs
`spp test --functional`. The temporary project is removed afterwards. Set `GENAPP_SPPT_RESULTS` to
keep the Surefire XML. Extra arguments go to Basic, so
`tests/run-spptest.sh tests/spptest --file LGTESTC1-01.spptest` runs a single file. An empty
selection fails: if Basic reports `0 passed, 0 failed`, check that Maven can resolve its plugins.

## Regenerate

The capture step needs the private translation work tree (the case generator `difftest.py`, the
runner and the generated candidate). It is listed here for completeness and cannot be run from
this repository alone.

```sh
python3 tests/tools/capture_spptest.py hook                  # in a scratch copy of the work tree
tools/build-spp.sh                                           # rebuild the candidate with the hook
python3 tests/tools/capture_spptest.py capture evidence captures
python3 tests/tools/export_spptest.py captures spptest inventory.json
python3 tests/tools/report_spptest.py inventory.json spptest results.json
```

`hook` patches only the scratch copy so that each scenario call is printed. `capture` fails
unless the candidate observation of every case equals the archived `spp` fingerprint.
`export_spptest.py` and `stage_spptest.py` only need Python 3.9 or newer.

## Limits

The S++ scenarios decide; the Java adapters carry the data. The suites therefore check decisions
(return codes, actions, messages, store classification, key arithmetic). COMMAREA bytes, table
and VSAM contents and the COBOL comparison remain in [evidence](../evidence/).
