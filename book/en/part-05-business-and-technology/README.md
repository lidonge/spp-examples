# Part V — Separating Business and Technology

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

Business scenarios describe participants, calculations, settlement and failure handling. We now examine the technical capabilities surrounding them: performance, security, reliability, observability, governance and evolution.

One shop order serves as the running example. Chapter 23 shows the two mechanisms of separation: interceptors, which wrap a service from above, and implementers, which replace the data structure below a declaration. Chapters 24 to 27 apply them to performance (caches and on-demand data), security (encryption, fingerprints, access control), reliability (idempotency and duplicate guards) and operations (observation, throttling, safe change). In every case APP selects the strategy and where it applies, and PHY binds the Java technical services, resources and protocols. SPP contains no technical calls. Chapter 27 builds a custom service hook step by step.

## Contents

- [Chapter 23 — Separating Business and Technology: Interceptors and Implementers](23-separation-benefits.md)
- [Chapter 24 — Performance: Caching, On-Demand Data and Optimisation Layers](24-performance-services.md)
- [Chapter 25 — Security Services: Encryption, Fingerprints, Access Control and Audit](25-security-services.md)
- [Chapter 26 — Idempotency, Duplicate Guards and Reliable Execution](26-reliability-services.md)
- [Chapter 27 — Observability, Resource Protection and Safe Technical Change](27-operations-and-evolution.md)

[Full Book Contents](../README.md)
