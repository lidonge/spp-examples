# Site sync audit, round 2, 2026-11-29

Baseline: spp-examples `0256232`, pinned Basic `61a3eb7`. Compared against Basic `main` at `286efe2`. Only merged changes are documented.

| Basic change | Site impact | Status |
| --- | --- | --- |
| Nested check ends the enclosing block; interchangeable local scopes; order-independent enums | Tutorial re-pinned; book chapter 15 states "at any depth of if/else" | fixed |
| `pick` expression | Tutorial and quantum-transfer notes re-pinned; book chapter 20 gains a `pick` example; new article | fixed |
| Explicit bound for every debited quantum position (`SPP_QUANTUM_BOUND_REQUIRED`), bound against provider attribute | Petstore (`fundShopWallet`, `receiveShopStock`) and bank-deposit (`depositCash`, `reverseCash`) scenes now bound the debited settlement positions with `[null, null]`; book chapters 17, 20, 29, the earlier article and the Petstore language tour updated; SDK samples re-pinned | fixed |
| LOCAL transaction without quantum transfers commits as plain JDBC | Book chapter 19 sentence; new article | fixed |
| Multi-take roles, composed QService deployment, organisation study | Not on Basic main | not documented |

Manual inputs re-pinned to `286efe2`; the user-guide local patch is unchanged and its upstream digest was refreshed. Both demos build and pass their tests against Basic `286efe2`. Chinese book material and `book/exports` are unchanged (see round 1).
