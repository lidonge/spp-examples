# Chapter 10 — Parallel Execution and Service Call Costs

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

Small business services make the model precise. But if every small service becomes a separate remote endpoint, each call adds communication, encoding, queueing and coordination costs. A scenario with ten steps would make ten network round trips. S++ keeps two things apart: the *business decomposition* (which services exist) and the *execution plan* (where and when they run). Independent waits can then overlap, and unnecessary calls can be avoided.

## Waiting Time and the Critical Path

Suppose the buyer query takes 40 milliseconds, the goods query 70 milliseconds, and the quotation that follows them 10 milliseconds. If the two queries are independent and there are enough resources to run them together:

```text
Serial:     40 + 70 + 10 = 120 ms
Concurrent: max(40, 70) + 10 + overhead = 80 ms + overhead
```

These are illustrative durations, not benchmark results. The best possible saving is 40 milliseconds, minus the cost of scheduling the two branches and joining them. Note that the total work is the same: overlapping steps shortens the wait, it does not make any step cheaper.

![Figure 10.1 — Serial and concurrent plans for the same steps (illustrative durations); the critical path bounds any parallel plan](../figures/part-02-service-cooperation/10-critical-path.svg)

*Figure 10.1 — Serial and concurrent plans for the same steps (illustrative durations); the critical path bounds any parallel plan.*

In general, for a dependency graph whose steps take times t₁, t₂ and so on, serial execution takes the sum of all of them. The longest chain of dependent steps, called the **critical path**, is the shortest time any parallel plan can reach. In the example the critical path is "goods query, then quotation": 80 milliseconds. Real waiting time also depends on contention for resources, communication and coordination. Running steps in parallel helps only when the waiting it removes is larger than the costs it adds.

## Three Complementary Mechanisms

| Mechanism | Effect | Example |
|---|---|---|
| Run independent services concurrently | Overlap database or network waits | `parallel { findBuyer; listProducts; }` |
| Merge quantum requests | Fewer trips to the quantum store, while each transfer keeps its own meaning | One quantum update with several transfers is sent and settled as one command |
| Run calculations and validations locally | No remote call for rules that only need prepared data | `priceLine` and `checkFundingAmount` run in the same process as the scenario |

The third mechanism is often the largest. In a typical microservice design, "calculate the discount" might be a call to a pricing service. In S++ a calculation only reads facts that are already loaded, so it can always run where the scenario runs, with no network call at all.

Independent ordinary saves can also overlap, after the quantum phase and the preparation they need. The dependency rules of Chapters 6, 7 and 9 still apply: neither merging nor concurrency allows arbitrary reordering.

## Performance Is Not Availability

Traditional microservices are often deployed separately for good reasons: isolation, independent scaling, team ownership. But every remote dependency that a scenario *requires* is one more thing that can fail. Running calls in parallel reduces waiting. It does not reduce the number of dependencies that must all succeed.

An illustrative calculation: if a scenario needs five remote services, and each is available 99.9 percent of the time and fails independently, the scenario succeeds only when all five do, about 99.5 percent of the time. With one remote dependency it would be 99.9 percent. Parallel calls do not change this.

Resources can also cancel the gains. A saturated database, a small connection pool or a shared thread pool can remove the benefit of parallel calls, or make the slowest requests slower. To compare designs fairly, use the same business rules and the same commit guarantees, and measure the distribution of response times, the throughput and the resources used. Appendix C develops the performance models and the experimental method. Chapter 11 covers the deployment choices that decide these costs.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](09-service-coordination.md) · [Next Chapter](11-deployment-granularity.md)
