# Chapter 11 — Minimum Service Granularity and Deployment Principles

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

How small should a service be? And should each service run in its own process? Many microservice designs answer both questions at once: one service, one deployment. S++ separates them. The smallest business service is a *modeling* boundary. Where it runs is a *deployment* choice, made later and changeable without touching the business source.

## Minimum Business Granularity

| Service | Smallest responsibility |
|---|---|
| Quantum update | One conserved change between a pair of quantum properties |
| Query, calculation, validation, ordinary update | One defined operation on a role |

A debit alone is not a complete quantum transfer; its counterpart is indispensable (Chapter 5). A role operation, such as querying the Buyer or calculating an order line amount, may use only some of the role's properties. A field read, a multiplication or a comparison is an expression *inside* such an operation. It is not a smaller business service, and making it one (a "get price" endpoint, a "multiply" endpoint) would add calls without adding meaning.

Larger units are built from these by calculation reuse and by scenarios. Merging several quantum transfers into one request (Chapter 10) does not change the smallest responsibility of each transfer.

## Role Granularity Does Not Decide Data Volume

A common worry is that a fine-grained role model loads too much data: if Buyer is played by Person, does every query load the whole person? It does not have to.

The compiler can collect, for each scenario, which properties its calculations, validations and saves actually use. Quotation may need the membership tier, eligibility may need the membership status, and delivery may need the address. A query for quotation then needs only the tier; the other customer data need not be loaded.

Caching works in the other direction. A request-level cache avoids reading the same buyer twice within one scenario. A shared cache can reuse facts that change rarely (product descriptions, for example) across requests. APP and PHY settings, together with a freshness policy, decide when such reuse is valid. Cached observations never replace the authoritative settlement of money or stock: a quantum update always settles against the current state.

So there are two separate tools. *On-demand loading* reduces the data per read; *caching* reduces the number of reads. Neither requires splitting a role into one service per property. Appendix C13 and Part V develop these optimizations.

## Deployment Granularity Is an Independent Choice

One process can host many independently defined services. As a rule of thumb:

- **Calculations and validations** work on prepared facts, so they usually run locally, in the same process as the scenario.
- **Queries** run locally or remotely, depending on which domain owns the facts. Independent queries can overlap.
- **Quantum updates** go to the quantum store; several transfers can be combined into one command when their contracts allow it.
- **Ordinary saves** follow the settlement and preparation phases (Chapter 7).

Separate deployment can still be justified by scaling, resource isolation or team ownership. Running services together reduces communication and may simplify coordination, without changing what each service is responsible for.

## The Same Model, Two Deployments

The pet store has four domains: customer, product, inventory and the shop itself (petshop). Its APP source declares two environments (from [petshop.app](../../../demos/petstore/src/main/spp/petshop/petshop.app)):

```app
application petstore {
    environment develop {
        deploy customer;
        deploy product;
        deploy inventory;
        deploy petshop;
        transactions {
            mode: LOCAL;
            resource: shopRecordsResource;
            ordinaryUpdates: PARALLEL;
        }
    }
    environment testing {
        deploy inventory;
        deploy petshop;
        quantum {
            system: UNIFIED_STORE;
            resource: shopLedger;
        }
    }
}
```

In `develop`, all four domains run in one process and share one local transaction resource (`mode: LOCAL`). A payment that moves money and saves a receipt commits in one local database transaction. In `testing`, the customer and product domains are separate applications (declared in their own APP files), and only inventory and the shop run here. Quantum changes go to one unified quantum store shared by the domains. The business source, every role, check, calculation and scenario, is the same in both environments. What differs is the cost of each call and the commit guarantees available.

![Figure 11.1 — The same pet store model in the develop and testing environments](../figures/part-02-service-cooperation/11-two-deployments.svg)

*Figure 11.1 — The same pet store model in the develop and testing environments.*

## Deployment Must Honor Transaction Boundaries

Services that run together and share a suitable transactional resource can commit quantum and ordinary changes in one local transaction. Services on separate resources or in separate processes need a supported coordination mechanism, or explicitly modeled phased settlement and recovery (Part IV). Running in one process does not by itself guarantee atomicity: two databases in one process still need coordination. Running distributed does not by itself provide a joint commit: something must coordinate it.

The rule is: model at the defined minimum; deploy according to dependencies, capacity, communication cost and transaction guarantees. Fine-grained business expression does not require fine-grained remote deployment.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](10-parallelism-and-costs.md) · [Next Chapter](../part-03-the-spp-language/12-layers.md)
