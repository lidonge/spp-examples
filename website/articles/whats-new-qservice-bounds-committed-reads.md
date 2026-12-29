# What's New in QService: Server-Side Bounds, Committed Reads and Replica Rebuild

> **Edition note (2026-12-06):** the open-source edition of S++ is now called **S++ Community**; the commercial edition is **S++ Enterprise** (see [editions](/editions/)). QService, described in this article, is part of S++ Enterprise. **Correction (2026-12-07):** QService no longer uses a sequencer; orders are written directly into the two books, so order entry needs no ordering. The section on per-market sequencing has been removed. Spaces also keep no journal (the asynchronous flow belongs to the space coordinator only), and a minority space now corrects per transaction by rolling back its own execution and re-applying the authoritative result, not by a whole-space copy; the replica rebuild described below is superseded in that respect. The rest of this article is unchanged.

This note follows [the previous summary](/articles/whats-new-pick-explicit-bounds-scopes/) and covers the QService reference runtime as of 30 November 2026. QService is the service that holds conserved quantum values for one or many S++ domains. The items below concern the service itself; the language rules for bounds are unchanged and are described in [chapter 20](/book/part-04-consistency-and-execution/20-quantum-execution/) of the book.

## Call bounds are enforced inside the command

A mutation in a logical command may carry an optional interval on the value the quantum takes after the command. The service checks it inside the quantum locks, together with the attribute's own bounds. If any leg would leave its interval the command fails with `LOWER_BOUND` or `UPPER_BOUND`, naming the offending quantum, and no leg is applied. There is no read-then-check window in which another command can slip in.

The interval is narrowed against the attribute's configured range, never widened. It is part of the command identity: a retry with the same key but a different interval is rejected, and a retained receipt can supply the original verdict. Restart recovery depends on the key format and storage profile (Chapter 20). A reversal repeats the interval so that it matches the original command, but it is not held to it, because it restores a previous state. The service advertises the feature as `INVOCATION_BOUNDS` on its capabilities endpoint.

## Reading the committed value

A new read endpoint returns the committed value of one logical quantum, with the business and physical values and the spaces that agree on it. The value is returned only when a majority of the active spaces hold it, so any command already acknowledged as successful is reflected. The read does not take part in the mutation lock set; it sees the value before or after a command being applied, never a torn one. Without a majority it answers with a retry hint, and an uninitialised quantum is reported as not found. The capability is `COMMITTED_READ`.

## Identity registry appends

The registry that gives each logical entanglement a stable identity used to rewrite and sync its whole file for every command that allocated an identity, so the cost of a command grew with the age of the deployment. It now appends only the new identities. A failed append is reconciled, and a torn tail is repaired by one rewrite before the next append.

## Replica rebuild

(As of 2026-12-07 a space joins by a block-by-block rolling snapshot from a normal space instead; see Chapter 20 for rolling space joins.) When no majority arrives in time the space coordinator now answers `UNKNOWN`, as the protocol states, instead of failing with a timeout.

## What has not changed

QService remains an adjunct to the language, selected by the application layer. These items change how the service verifies and records a command, not what a scenario says.
