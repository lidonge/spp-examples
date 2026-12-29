# Traccar motion and overspeed events on S++

<!-- facts:begin (generated from demos/facts.json by tools/demo_facts.py; do not edit) -->

**S++ at a glance**

| | |
| --- | --- |
| Original | Traccar, Java, Apache-2.0. 149 lines in scope (layout-neutral). |
| S++ lines | 107 effective lines: 50 declarations, 57 logic. S++ is 0.72 of the original. Counted by one layout-neutral rule on both sides (tools/loc.py): code lines only, no blanks, comments or imports, a wrapped statement counts once. |
| Equivalence | 2,560 sequences, 2,802 events, 23,992 compared fields, 0 differences against the original Java. |
| Performance | PostgreSQL throughput has not been published for this example. |
| Deployment | S++ Community supports single-process execution. Enterprise adds distributed routing and transaction coordination (built on open-source Seata and DTM), with sagas and TCC settlement. Deployment options depend on the example and target. See the recorded runs for tested configurations. |
| Advantages | Concise: 0.72 of the original size, with the equivalence evidence above. |

<!-- facts:end -->

[Traccar](https://github.com/traccar/traccar) is a widely used open-source GPS tracking server written in Java (Apache-2.0). This directory holds two of its event state machines rewritten in S++: `OverspeedProcessor` (speed above the limit times a multiplier for a minimal duration, with the geofence that owns the limit) and `MotionProcessor` (moving and stopped events from the motion flag, with trip distance, trip duration, parking duration, no-data gap and optional ignition rules). The S++ version is checked against the original Java on 2,560 position sequences with 0 differences.

| What | Where |
| --- | --- |
| S++ source (one file) | [`spp/fleet.spp`](spp/fleet.spp), APP declaration [`spp/fleet.app`](spp/fleet.app) |
| Case grid generator | [`oracle/cases.py`](oracle/cases.py) |
| Oracle: feeds the sequences to the unmodified Java processors and prints every event and the final state | [`oracle/Oracle.java`](oracle/Oracle.java) |
| Comparison, mutation check, line counts | [`evidence/`](evidence/) |
| Scripts | [`tools/`](tools/) |

The original Java is not copied into this repository. `tools/fetch-upstream.sh` clones Traccar at the pinned commit `5b477ef83aa1951eedfb47b47701ae116f7ad59a` and compiles the two processors with `javac` over the whole source path (a full Traccar build needs Gradle; protocol classes that need Netty are never loaded), using dependency jars from Maven Central. Traccar is licensed under the Apache License 2.0, and so is this translation; see [`NOTICE`](NOTICE) and [`LICENSE`](LICENSE).

Only the state processors are compared, not the event handlers that read attributes and geofences from the cache, and not the newer `NewMotionProcessor` (great-circle distances in floating point).

## Results

| Unit | Upstream | S++ scenario | Cases (sequences of 1-16 positions) | Events | Compared fields | Differences |
|---|---|---|---:|---:|---:|---:|
| Overspeed | `OverspeedProcessor.updateState` | `overspeedEvents` | 1,280 | 848 | 9,776 | 0 |
| Motion | `MotionProcessor.updateState` | `motionEvents` | 1,280 | 1,954 | 14,216 | 0 |

* **2,560 sequences, 2,802 events, 23,992 compared fields, 0 differences** ([`evidence/difftest.txt`](evidence/difftest.txt)). Speeds and distances are on a 0.5 grid and multipliers are exactly representable (1, 1.25, 1.5, 2), so the original's binary doubles and the S++ decimals take the same branches. Times are epoch milliseconds.
* **The grid catches deliberate bugs.** 31 hand mutants of the S++ (thresholds, comparison strictness, times, ids, flags, clearing of the trip state) are listed in [`evidence/mutants.txt`](evidence/mutants.txt): all 31 are caught by differences.
* **Size: 149 lines of Java become 107 lines of S++ (0.72 times), counted by one layout-neutral rule on both sides.** Logic: 83 against 57 (0.69); the Java side is `updateState` of both processors and `checkEvent`. Declarations: 66 against 50 (0.76); the Java side is the two state classes without their device persistence (`fromDevice`, `toDevice`), which are getters and setters, the S++ side declares the request, the position, the event and the processor state. Counting rule (identical on both sides): blank lines, comment lines, imports and lines that hold only delimiters are not counted, and a statement wrapped over several lines counts once; see [`tools/loc.py`](tools/loc.py), [`tools/loc-slice.txt`](tools/loc-slice.txt) and [`evidence/loc.txt`](evidence/loc.txt).
* The comparison covers a synthetic grid. It is evidence, not a proof of equivalence.

## What the S++ looks like

The overspeed machine is one pass over the positions; the report is the same `if` for a speed that has just crossed the limit and for one that has been above it:

```spp
if (overspeed.over && overspeed.timed && r.fixTime - overspeed.since >= overspeed.minimalDuration) {
    overspeed.events += {step: overspeed.cursor, kind: Kind.OVERSPEED, positionId: r.id,
        time: r.deviceTime, speed: r.speed, limit: overspeed.limit, geofenceId: overspeed.fenceId};
    overspeed.timed = false;
    overspeed.fenceId = 0;
}
```

An event is appended with `events += {...}`, and the three-line reset of a finished or never started trip is one calculate (`clearPeriod`) called from three places.

## Run

Needs the S++ Basic command line (`BASIC_CLI_JAR`), a Maven repository with the generated-code dependencies (`SDK_M2`), JDK 25 and network access to Maven Central and GitHub:

    tools/fetch-upstream.sh && tools/build-spp.sh && tools/difftest.py && tools/mutate.py
    python3 tools/loc.py .scratch/upstream/ < tools/loc-slice.txt && python3 tools/loc.py --spp spp/fleet.spp
