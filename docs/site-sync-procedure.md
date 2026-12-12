# Site sync procedure

How the public site (`website/`, `book/en/`, `demos/`) follows the Basic SDK and QService. Written after round 1 (`docs/site-sync-audit-2026-11-29.md`). The acceptor runs it after every merge to Basic `main` or QService `main`; production publication stays the maintainer's separate action.

## 1. Find what changed

```sh
cd <basic checkout>; git fetch origin
git log --format='%h %ad %s' --date=short <last-synced>..origin/main
git diff --stat <last-synced>..origin/main -- docs examples sdk-tools/docs sdk-tools/samples lang/src/main/resources/diagnostics
```

`<last-synced>` is `website/manuals/upstream.json` -> `revision`. For QService use the revision recorded in the last audit file. Record the new revisions in the next audit file.

## 2. Triggers

| Upstream change | Update on the site |
| --- | --- |
| `examples/demos/**` (demo sources, tests, poms, web client) | Copy `demos/` from Basic's `examples/demos`, **excluding `docs/legacy-source`**; restore relative `../../book/references/` links in the demo `AGENTS.md`; run the formatter; rebuild demos |
| Syntax or semantics of SPP/APP/PHY (new keyword, removed feature, new diagnostic code, changed check/transaction/locking rule) | grep the book, guide, home page, articles for the old form; edit chapters and `complete-manuscript.md` together; add a line to the "What's new" article or a new one |
| `docs/tutorial/*`, `sdk-tools/docs/*`, `sdk-tools/samples/{tutorial,custom-services}/**` | Re-pin the manuals (step 4) |
| `docs/quantum-transfer.md`, other `docs/*.md` | Read for rules that contradict the tutorial or the book (the locking paragraph was such a case); no direct copy |
| `lang/src/main/resources/diagnostics/*` | Optional: cite codes in the book; the site does not publish the directory |
| JDK, Maven or plugin baseline (`pom.xml`) | Root and demo `pom.xml`, `README.md`, `docs/toolchain.md`, chapter 22 |
| QService docs, benchmarks, SPI | Only if the site already describes the point (appendix F5, article on deployment). Quote only numbers present in the QService repository, with the commit. Otherwise record "not covered" in the audit |
| Feature on an unmerged branch | Do **not** document as current. List it in the audit under "not documented" |
| Paid-module (`appframe-channels`) manual | Out of scope here; its digest in `website/manuals/commercial/upstream.json` changes only when that manual is reviewed |

## 3. Work area

```sh
git clone https://github.com/lidonge/spp-examples.git spp-examples-sync && cd spp-examples-sync
git switch -c site/sync-<date>
python3 -m venv .venv && .venv/bin/pip install -r website/requirements.txt
```

Never edit `website/dist` by hand. Never copy customer or legacy material: no customer program names or bank-internal codes, no `legacy-source`, nothing from any private migration project, no personal data.

## 4. Re-pin the SDK manuals

1. Copy every path listed in `website/manuals/upstream.json`, plus any new file under `sdk-tools/samples/{tutorial,custom-services}`, from Basic at the target revision into `website/manuals/inputs/`.
2. Check each new link in the copied Markdown resolves to a published page. A link into the unpublished source tree must become plain text (record it as a local patch).
3. Update `revision`, `branch` and each `sha256` in `upstream.json`. A locally patched file also carries `upstreamSha256` and `localPatch`; drop the patch as soon as upstream fixes the text.
4. `build_manuals.py` fails closed if a hash differs or a link is unpublished.

## 5. Verify the demos against Basic

```sh
# JDK 25 and a Maven repository reserved for the sync (-Dmaven.repo.local=...)
cd <basic checkout at the target revision>
mvn -q -Pbasic -DskipTests install
cd <spp-examples checkout>
mvn -B clean test
```

Use a copy of an already populated Maven repository when the network is restricted (`-o`). Expect zero failures; the opt-in performance probe is skipped. A failure means the demo or the site text is wrong, not the test.

## 6. Rebuild and check

```sh
.venv/bin/python website/format_demo_sources.py --check
.venv/bin/python website/build_book.py
python3 website/check_site.py
python3 tools/check_public_sources.py
python3 tools/check_english_demo_docs.py
```

Also run the maintainer's private-name scan over `demos`, `website`, `book/en` and `docs` (kept outside this repository so that it does not list the names it looks for) and confirm there is no new hit compared with the default branch; check that no `legacy-source` directory was copied.

## 7. Acceptor checklist after each Basic or QService merge

- [ ] New upstream revision(s) recorded; commit list read, not only the summary.
- [ ] Demo sources re-copied; `legacy-source` absent; formatter clean.
- [ ] `mvn -o clean test` in the repository: zero failures.
- [ ] Old-syntax grep over `book/en`, `website/static`, `website/articles` is empty (type-qualified `Role.field` in snippets, `-=` / `+=` on quantum fields, named parameters, removed keywords).
- [ ] `complete-manuscript.md` and the chapters agree (same edit applied to both).
- [ ] Every SPP, APP and PHY block of the book compiles with the new SDK: `python3 tools/check_book_snippets.py --jar <spp-basic-cli.jar> --excerpt-root demos/petstore ... --basic-root <spp-basic checkout>` (see the tool's docstring; contexts for excerpts are in `tools/book_snippet_contexts.py`). Run it on JDK 25.
- [ ] Manuals re-pinned; every `localPatch` still needed.
- [ ] "What's new" article extended or a new one added, dated.
- [ ] Unmerged-branch features not described as current.
- [ ] QService statements only from QService docs, numbers with commit.
- [ ] Private-name scan clean; no `legacy-source`; no personal data.
- [ ] `build_book.py`, `check_site.py`, `check_public_sources.py`, `check_english_demo_docs.py` pass; `website/dist` is ignored by Git.
- [ ] Audit file `docs/site-sync-audit-<date>.md` written: fixed, gap, upstream, unverified.
- [ ] Commit locally; the maintainer reviews, merges and publishes.

## 8. Publication (maintainer only)

After merging the branch on the default branch: `tools/deploy-website.sh` with `SPP_SITE_HOST` and `SPP_SITE_DIRECTORY` set (it reruns the site and source checks, then copies `website/dist`). The sync never deploys.
