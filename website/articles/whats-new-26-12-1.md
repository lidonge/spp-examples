# What's New in S++ 26.12.1

S++ 26.12.1 is the first patch release of 26.12 "Altair", released on 2026-12-14. It contains fixes and no new language features. The full list, per component, is in the [release notes](/releases/26.12/#26-12-1).

## QService (S++ Enterprise)

- **Vote mode, differing bounds.** When two binding registries define the same physical position with different limits, for example several space coordinators sharing one space group, a later transfer with a looser limit could publish ahead of an undecided one. Such transfers now wait. Only deployments with two registries on the same position were affected; hosted vote was not.
- **Vote mode, committed value outside the shared bounds.** Transfers on one position overlap only while the committed value is inside the shared bounds; otherwise they wait. Same deployments as above.
- **Hosted bound collections.** A collection that APP binds with `bind X.f implementation` is now stored in that class on the hosted path. Before, the binding was ignored there. If the class cannot be used on the hosted path, the build fails with `PUSH_COLLECTION_BINDING_UNSUPPORTED`.
- **License soft limit.** QService reads a signed license file with a transaction-rate limit and an expiry date. Exceeding either only logs, appears in the status JSON and Prometheus gauges, and sends a report. Nothing is ever blocked. Without a valid license QService runs in an evaluation state with a warning.

## S++ Community

- **Hosted generator.** The compiler side of the bound-collection fix: the generated hosted unit names the collection binding. `hosted.atomic.typedTransfers` and `hosted.atomic.coalesceCredits` are now documented APP keys.

## Demos and book

- The bank-deposit and petstore demos build on S++ Community without `allowQuantumIntercept`, because they no longer intercept quantum services. Their tests use a single-caller harness, the APP files no longer use `concurrency: snapshot`, and the petstore APP uses `readCache`.
- Book: Appendix I covers hosted collection bindings; Chapter 20 states how vote-mode amounts are defined; Chapters 38 and 39 and the exchange demo guide state that the public exchange demo runs in memory mode and does not recover after a restart.

The distributed module (spp-distributed) has no code changes; its 26.12.1 tag marks the same code as 26.12.0.
