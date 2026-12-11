# Part V — Separating Business and Technology

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

Business scenarios describe participants, calculations, settlement and failure handling. We now examine the technical capabilities surrounding them: performance, security, reliability, observability, governance and evolution.

Using different needs of one order, this part introduces caches, on-demand data, protection, idempotency, duplicate guards and governance. APP selects strategies and interception scope; PHY binds Java technical services, resources and protocols. New technical implementations can extend capabilities without technical calls in SPP. Chapter 23 introduces binding, the two ways of separating business from technology (interceptors that wrap a service from above, implementers that wrap a declaration from below), and Chapter 27 a custom implementation; each capability must fit its actual interface.

## Contents

- [Chapter 23 — Benefits of Separating Business and Technology](23-separation-benefits.md)
- [Chapter 24 — Performance Through Caching and On-Demand Data](24-performance-services.md)
- [Chapter 25 — Encryption, Fingerprints and Security Services](25-security-services.md)
- [Chapter 26 — Idempotency, Duplicate Guards and Reliable Execution](26-reliability-services.md)
- [Chapter 27 — Runtime Governance and Technical Evolution](27-operations-and-evolution.md)

[Full Book Contents](../README.md)
