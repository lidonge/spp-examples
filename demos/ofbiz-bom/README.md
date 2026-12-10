# Apache OFBiz manufacturing BOM explosion on S++

[Apache OFBiz](https://github.com/apache/ofbiz-framework) is a long-established open-source ERP framework written in Java (Apache-2.0). This directory holds one of the core algorithms of its manufacturing module rewritten in S++: the explosion of a bill of materials (BOM) into the list of components and quantities needed to make a product. The S++ version is checked against the original Java on 9,800 cases with 0 unexplained differences.

| What | Where |
| --- | --- |
| S++ source, assembled (one file, 463 code lines) | [`spp/bom.spp`](spp/bom.spp), APP declaration [`spp/bom.app`](spp/bom.app) |
| The same source in parts: declarations, 21 calculates, the scenario | [`parts/`](parts/), [`frag/`](frag/) (`tools/assemble.sh` joins them) |
| Case grid and the original code's results (gzip, 14 MB and 4.6 MB unpacked) | [`cases/grid.jsonl.gz`](cases/grid.jsonl.gz), [`expected/grid.jsonl.gz`](expected/grid.jsonl.gz) |
| Oracle driver that runs the original `BOMTree` and `BOMNode` | [`oracle/driver/Oracle.java`](oracle/driver/Oracle.java), one stand-in class in [`oracle/stub/`](oracle/stub/) |
| Comparison, mutation check and line counts | [`evidence/`](evidence/) |
| Scripts | [`tools/`](tools/) |

The original Java is not copied into this repository. `tools/fetch-upstream.sh` downloads it at the pinned commit `60ca334481a9a83f94ec9b58eb81b9bae6719068` (trunk, 2026-12-06). OFBiz is licensed under the Apache License 2.0, and so is this translation. See [`NOTICE`](NOTICE) and [`LICENSE`](LICENSE).

## What the slice does

The explosion of `BOMTree` and `BOMNode` in `applications/manufacturing/.../bom`:

* the root: the product itself, its `PRODUCT_MANUFACTURED` link, or, for a variant without a BOM, the BOM of its virtual product with the original product kept as the substituted node;
* the children of a node: BOM lines of the requested type that are effective on the date (`fromDate` inclusive, `thruDate` exclusive), in sequence order; a node without lines falls back to the lines of its substituted node;
* virtual components are replaced through the manufacturing rules (`ProductManufacturingRule`): feature condition, `OR` operator, quantity override, rules of the part and of the node, rules of the substituted node;
* the quantity of a child is the parent's quantity times the line quantity times the scrap factor (`1 + scrap / 100`; a scrap outside -100 to 100 is ignored, a negative scrap is salvage);
* the printed list in pre-order with the depth of every line, with the options to leave out work-in-progress items and to explode a single level; the summed quantity per part; whether the tree is configured.

Out of scope: the entity engine (the oracle gives the original code its own stand-ins for the database), screens and Groovy, service plumbing (the product variant service, custom quantity services), implosion, `isWarehouseManaged`, manufacturing order creation, start dates, and MRP. The explosion could be isolated, so MRP was not needed.

## Results

* **9,800 cases, 352,807 compared fields, 0 unexplained differences.** 9,635 cases match the original exactly. In the other 165 the original crashes with a `NullPointerException` and the S++ returns a named outcome; there the comparison expects that outcome (see below). See [`evidence/difftest.txt`](evidence/difftest.txt).
* **The grid catches deliberate bugs.** Eight one-line mutants were put into the S++ one at a time. See [`evidence/mutants.txt`](evidence/mutants.txt).
* **Size: 463 lines of S++ against 786 lines in the two Java classes (0.59), with a caveat.** `BOMTree` and `BOMNode` hold more than the slice (implosion, warehouse management, the manufacturing order helpers), so the Java figure is an upper bound of what was translated; a method-level count of the slice was not made. The recursion of the Java is a state machine in S++ (below), which adds lines. See [`evidence/loc.txt`](evidence/loc.txt).
* The comparison covers the synthetic grid. It is evidence, not a proof of equivalence.

The grid (`tools/gen-cases.py`, seeded) has families for basic trees (depth 1 to 4, branching 1 to 4, shared components), effective dates, scrap factors, root resolution, virtual products with rules, excluded WIP and single level, dangling components, rules of the substituted node, deep chains, rule priority and sequence ties.

### Classified departures: crashes of the original (165 cases)

The S++ gives a named outcome exactly where the original throws a `NullPointerException`. The oracle records the throwing frame and the adapter maps it:

* `DANGLING_COMPONENT` (162 cases): a component product that is not in the product table, a crash in the `BOMNode` constructor;
* `RULE_DISCARD` (3 cases): a rule with an empty substitute discards a virtual component, and the original crashes after the rule loop.

`NO_ROOT` (the requested, manufactured-as or virtual product is missing, giving an empty tree without a crash) is an exact match.

### Original behaviour reproduced on purpose

* `thruDate` is exclusive and `fromDate` inclusive; a missing quantity is 1; a scrap outside (-100, 100) is ignored; a missing scrap is 1.
* `getRootNode()` returns the parent, not the root: below depth 1 the product id used for the rules is null, so only rules without a product id match. A mutant that switches this off is caught.
* The link-rule stage of the configurator is dead code in the original (its result is overwritten by the node-rule stage); only part rules and node rules can substitute.
* The root's substituted node is always the original product, and the children of a node without BOM lines come from its substituted node.

### Grid limits

Sequence numbers are at least 1; lines with equal sequence numbers are ordered by `productIdTo` as text for a node's own lines and by row order for a substituted node's lines (a mutant without the tie-break is caught); quantities and scrap have at most two decimals; no cycles (the original recurses without end); a rule substitute that is missing from the product table is not in the grid.

## How the S++ is built

S++ has no recursion, so the tree walk is a state machine over `Frame` rows (the row number is the level; each frame keeps its owner, the cursor of the last child taken, the quantity and a printed flag). Children are listed by repeatedly taking the active line with the smallest sequence number above the cursor, so no child list is built. Pre-order lines are appended to a `Line[]` list with `Line[] += {...}` and quantity sums to a `Sum[]` list. Quantities are `BigDecimal(60,40,DOWN)`: the original multiplies without rounding, and the grid keeps every scale exact. Effective dates are the S++ `Date` type, with null meaning no limit.

```spp
atomic calculate emitLine(Run, Line[]) {
    Line[] += {partNo: Run.chPart, depth: Run.level, quantity: Run.chQty, multiplier: Run.chMult, scrap: Run.chScrap, subst: substitute, rule: Run.chRule};
}
```

## How the comparison is built

1. `tools/gen-cases.py` writes the seeded grid of BOM worlds and queries (`tools/unpack.sh` unpacks the stored one).
2. `tools/build-oracle.sh` downloads the pinned source, resolves the external jars with Gradle (every library pinned in OFBiz's `gradle/libs.versions.toml`), and compiles the closure of `BOMTree` and `BOMNode` straight from source with `javac`. No Gradle build of OFBiz, no server and no database are involved. `oracle/driver/Oracle.java` drives the original classes; the `Delegator` and `LocalDispatcher` are `java.lang.reflect.Proxy` objects over the case fixtures, the original `EntityCondition` and `EntityUtil` do the filtering and ordering, and `GenericValue` is the original class over a hand-built entity model. `tools/run-oracle.sh` writes `expected/grid.jsonl`.
3. `tools/build-spp.sh` generates Java from `spp/` with the S++ Community CLI and compiles it. `tools/bom_cases.py` turns the grid into service requests and expected values (dates as ISO text, fixed blocks of frame, line and sum rows, and the mapping of the crashes to the named outcomes).
4. `tools/difftest.py` runs every request through the generated explodeBom scenario and compares each field, reporting the classified cases separately.

The first drafts of the calculates came from a local code model trained on S++, working from one rule card per Java method, with a symbol, compile and sample-comparison gate; the lead model corrected or rewrote the rest and wrote the reference versions it compared against.

## Run it

Requirements: Git, curl, unzip, Python 3.9 or newer, JDK 25, the S++ Community CLI jar, and a Maven repository with H2 2.2.224, MyBatis 3.5.15, jakarta.annotation-api 2.1.1, jakarta.validation-api 3.0.2, swagger-annotations 2.2.17 and jackson-databind-nullable 0.2.6.

```bash
export JAVA_HOME=/path/to/jdk-25
export BASIC_CLI_JAR=/path/to/spp-basic-cli.jar
export SDK_M2=/path/to/maven/repository        # default ~/.m2/repository

# S++ against the stored results of the original
tools/unpack.sh && tools/assemble.sh && tools/build-spp.sh && python3 tools/bom_cases.py grid
python3 tools/difftest.py --cases .scratch/cases.jsonl --expected .scratch/expected.jsonl --classified .scratch/classified.txt

# Optional: rebuild the original's results (downloads OFBiz, Gradle 9.9.0 and the libraries)
python3 tools/gen-cases.py && tools/build-oracle.sh && tools/run-oracle.sh cases/grid.jsonl expected/grid.jsonl

# Optional: mutation check and line counts
tools/mutants.sh
python3 tools/loc.py .upstream/ofbiz < tools/loc-slice.txt
python3 tools/loc.py --spp spp/bom.spp
```

`GRADLE_URL`, `MAVEN_PUBLIC_URL` and `OFB_URL` select other download locations (mirrors); `OFB_WORK` moves the dependency cache (default `.scratch/oracle-work`).
