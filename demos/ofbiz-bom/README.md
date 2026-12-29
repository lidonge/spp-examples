# Apache OFBiz manufacturing BOM explosion on S++

<!-- facts:begin (generated from demos/facts.json by tools/demo_facts.py; do not edit) -->

**S++ at a glance**

| | |
| --- | --- |
| Original | Apache OFBiz manufacturing, Java, Apache-2.0. 229 lines in scope (layout-neutral). |
| S++ lines | 154 effective lines: 70 declarations, 84 logic. S++ is 0.67 of the original. Counted by one layout-neutral rule on both sides (tools/loc.py): code lines only, no blanks, comments or imports, a wrapped statement counts once. |
| Equivalence | 9,800 cases, 343,270 compared fields, 0 unexplained differences against the original Java (165 cases classified: the original crashes with a NullPointerException). |
| Performance | PostgreSQL throughput has not been published for this example. |
| Deployment | S++ Community supports single-process execution. Enterprise adds distributed routing and transaction coordination (built on open-source Seata and DTM), with sagas and TCC settlement. Deployment options depend on the example and target. See the recorded runs for tested configurations. |
| Advantages | Concise: 0.67 of the original size, with the equivalence evidence above. |

<!-- facts:end -->

[Apache OFBiz](https://github.com/apache/ofbiz-framework) is a long-established open-source ERP framework written in Java (Apache-2.0). This directory holds one of the core algorithms of its manufacturing module rewritten in S++: the explosion of a bill of materials (BOM) into the list of components and quantities needed to make a product. The S++ version is checked against the original Java on 9,800 cases with 0 unexplained differences.

| What | Where |
| --- | --- |
| S++ source, assembled (one file, 154 code lines) | [`spp/bom.spp`](spp/bom.spp), APP declaration [`spp/bom.app`](spp/bom.app) |
| The same source in parts: declarations, 5 calculates, the scenario | [`parts/`](parts/), [`frag/`](frag/) (`tools/assemble.sh` joins them) |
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

* **9,800 cases, 343,270 compared fields, 0 unexplained differences.** 9,635 cases match the original exactly. In the other 165 the original crashes with a `NullPointerException` and the S++ returns a named outcome; there the comparison expects that outcome (see below). See [`evidence/difftest.txt`](evidence/difftest.txt).
* **The grid catches deliberate bugs.** Twelve small mutants (one changed rule each) were put into the S++ one at a time. See [`evidence/mutants.txt`](evidence/mutants.txt).
* **Size: 154 lines of S++ against 229 lines of the original (0.67), counted by one layout-neutral rule on both sides.** The original count is method-level: only the methods, fields and entity columns this slice translates (`tools/loc-slice.txt`). Logic: 84 S++ lines against 182 Java lines (0.46). Declarations: 70 against 47 (1.49): the S++ declares the walk state that the Java keeps on the call stack, the printed lines and sums that the Java keeps as `BOMNode` objects, the parameters as a contract, and named outcomes for the crashes. Counting rule (since 2026-12-10, layout-neutral, identical on both sides and in every language): blank lines, comment lines, imports and lines that hold only delimiters (`{`, `}`, `)`, `];`, `});`, Ruby `end`) are not counted, and a statement or declaration wrapped over several lines counts as one line, so line breaks and brace placement do not change the numbers. The rule is written at the top of [`tools/loc.py`](tools/loc.py). See [`evidence/loc.txt`](evidence/loc.txt).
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

S++ has no recursion, so the tree walk is a loop over `Node` rows, appended in visiting order. The nodes that are not `done` are the path from the root to the node being explored, so the open node is `nodes[done == false].last` and its parent is the last node one level up. Each step either takes the next BOM line of the open node (the line with the smallest key above the node's cursor: sequence number, `productIdTo` tie text, row) and appends the configured child, or marks the node done. Lookups are filters (`assocs[partNo == owner && assocType == run.bomType && live].first`), the printed lines are appended with `lines += {...}` and a sum is found and added to in one step. The effective-on-the-day test of `filterByDate` is computed once per row. Quantities are `BigDecimal(60,40,DOWN)`: the original multiplies without rounding, and the grid keeps every scale exact. Effective dates are the S++ `Date` type, with null meaning no limit.

```spp
atomic calculate visit(Run, Part[], Node[], Line[], Sum[]) {
    Node node = nodes.last;
    if (node.printed) {
        lines += {partNo: node.partNo, depth: node.depth, quantity: node.quantity, multiplier: node.multiplier, scrap: node.scrap,
                  subst: node.subst, rule: node.rule};
    }
    Sum sum = sums[partNo == node.partNo].first;
    if (sum == null) {
        sums += {partNo: node.partNo, quantity: node.quantity};
    } else {
        sum.quantity += node.quantity;
    }
    Part part = parts[partNo == node.partNo].first;
    run.virtualSeen = run.virtualSeen || part.isVirtual;
}
```

## How the comparison is built

1. `tools/gen-cases.py` writes the seeded grid of BOM worlds and queries (`tools/unpack.sh` unpacks the stored one).
2. `tools/build-oracle.sh` downloads the pinned source, resolves the external jars with Gradle (every library pinned in OFBiz's `gradle/libs.versions.toml`), and compiles the closure of `BOMTree` and `BOMNode` straight from source with `javac`. No Gradle build of OFBiz, no server and no database are involved. `oracle/driver/Oracle.java` drives the original classes; the `Delegator` and `LocalDispatcher` are `java.lang.reflect.Proxy` objects over the case fixtures, the original `EntityCondition` and `EntityUtil` do the filtering and ordering, and `GenericValue` is the original class over a hand-built entity model. `tools/run-oracle.sh` writes `expected/grid.jsonl`.
3. `tools/build-spp.sh` generates Java from `spp/` with the S++ Community CLI and compiles it. `tools/bom_cases.py` turns the grid into service requests and expected values (dates as ISO text, empty node, line and sum lists that the S++ appends to, a check that no row follows the last printed line or sum, and the mapping of the crashes to the named outcomes).
4. `tools/difftest.py` runs every request through the generated explodeBom scenario and compares each field, reporting the classified cases separately.

The first version of the calculates was drafted by a local code model trained on S++ and corrected by the lead model; the current version is a rewrite for conciseness by the lead model (463 to 184 lines), checked on the same grid and mutants.

## Run it

Last checked with the S++ Community CLI built from spp-basic main 8acf569 (current syntax: `decimal(p,s,mode)`, filters `[a == b]`, `+= 1`, `x.roundHalfUp(n)`, `Scenario name = calculate;`). The recorded test counts below are unchanged by that migration.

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
tools/fetch-upstream.sh
python3 tools/loc.py .upstream/ofbiz < tools/loc-slice.txt
python3 tools/loc.py --spp spp/bom.spp
```

`GRADLE_URL`, `MAVEN_PUBLIC_URL` and `OFB_URL` select other download locations (mirrors); `OFB_WORK` moves the dependency cache (default `.scratch/oracle-work`).
