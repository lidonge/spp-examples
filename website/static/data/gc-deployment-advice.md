# GC configuration for generated matching services

Recommended JVM flags for a process that hosts a matcher, or any other single-thread hot loop with a large retained heap (Linux, JDK 25, G1):

```
-Xms6g -Xmx6g -XX:+UseG1GC -XX:-G1UseAdaptiveIHOP -XX:InitiatingHeapOccupancyPercent=95
```

Use a fixed heap (`-Xms` equal to `-Xmx`) sized so that the retained data and one round of working set stay well below 95 % of the heap. The 6 GB heap above is what the single-market test used; size yours to your own order book.

## Why

With default G1, adaptive IHOP learns its initiating threshold from earlier cycles. A service that retains a large heap and then allocates a few large arrays can end up in a state where a G1 concurrent-mark cycle starts at the first humongous allocation and runs through the whole working window. The concurrent-mark threads compete with the matcher for cores, and the write-barrier slow path slows the matcher thread itself. The visible effect is bimodal, hard-to-repeat throughput. The flags above set a fixed initiating occupancy threshold for this workload.

## Measured effect

S++ Exchange order matching, 1 million orders, one caller, fully generated code, AWS c8a.2xlarge (AMD EPYC 9R45, Zen 5, 8 vCPU dedicated, one thread per core), Linux, JDK 25 Temurin, 6 GB fixed heap:

| GC setting | Orders per second |
|---|---|
| Flags above (median of 5 runs; spread about 18 %) | about 1.56 million |
| JVM default G1 (median of 3 runs; spread about 2 %) | about 880,000 |

Results vary by host and workload. The tables identify the run count and the observed spread where available.

## Consequences to plan for

- Monitor heap occupancy and collection behavior under the intended workload.
- When you publish or compare numbers, measure with both settings and state the hardware.
- The flag pair is a deployment recommendation, not an S++ or APP setting: the runtime does not set JVM flags for you.
