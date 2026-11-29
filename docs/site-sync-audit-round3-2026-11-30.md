# Site sync audit, round 3, 2026-11-30

Baseline: spp-examples `51c6352` (round 2, pinned Basic `286efe2`). Compared against Basic `main` (still `286efe2`, no newer merged commit) and QService `main` at `deb4c116`.

| Change | Site impact | Status |
| --- | --- | --- |
| Basic: scope fix, `pick`, explicit bounds, plain-JDBC LOCAL | Done in round 2 (book 15, 17, 19, 20, 29, tutorial, demos, article) | verified, no further gap |
| Basic: multi-take roles (A-032) | Not on Basic `main` | not documented |
| QService: invocation bounds enforced inside the command | Chapter 20 sentence; new article | fixed |
| QService: `COMMITTED_READ` endpoint and capability | New article | fixed |
| QService: append-only identity registry | New article | fixed |
| QService: per-market sequencing domains, sequencer vote and repair fix | New article (no figures quoted) | fixed |

Pending items from round 1:

- Tutorial plural-find locking text: the re-pinned upstream tutorial no longer says plural finds lock rows; no local patch exists. Closed.
- `/sdk/validation/`: upstream `tutorial-validation.md` is unchanged since 2026-10-23 (its test counts predate November). The page keeps its date label. A local patch would misstate who ran the validation. Open upstream.

Demos: re-run against Basic `286efe2` (see the check results in the sync report); the debit bounds were added in round 2.
