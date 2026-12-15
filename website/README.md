# S++ website and publication tools

The production website is <https://servpp.com/>. Its public English pages include the project introduction, guide, examples, English book and source browser. Book publication is reserved-rights under `../book/COPYRIGHT.md`; the website code is MIT-licensed.

## Platform and public source entry points

The main navigation links to <https://platform.servpp.top/login> and the independent
Apache-2.0 S++ Community source (formerly the basic SDK) at <https://github.com/lidonge/spp-basic>.
The repository keeps its current URL until the planned rename to spp-community. The homepage
Source navigation links directly to <https://github.com/lidonge/spp-basic/tree/main/examples>.
The existing `/sources/` browser and source-file URLs remain available for book
references and direct links. Requirement HOME-SOURCE-20261023-v1 changes only
the homepage navigation destination; `check_site.py` verifies that destination.
Neither source repository requires a platform account. The examples repository's
MIT code license does not relicense its reserved-rights book.

The platform keeps its own origin, cookies, OAuth callback and backend policy;
this integration adds links, not an iframe or a replacement for the static site.
The homepage currently states that public registration is not open. Update that
statement and its site-check assertion only after the platform's real registration
acceptance and enablement, not merely after adding a navigation link.

The site checker allows only these two approved GitHub repositories and the exact
basic-repository examples directory;
private compiler history and commercial repositories remain unpublished.

## Inputs and generated output

The developer guide links to `/sdk/communication-services/`, the public integration
manual for the `appframe-channels` module, an S++ Enterprise component. Its reviewed
Markdown and digest are in `manuals/commercial/`, separate from the Apache-2.0
S++ Community SDK import. Only user documentation is published; commercial implementation
and credentials are excluded. The page identifies the documentation's MIT license
and the implementation's commercial terms. Update the digest whenever the reviewed
manual changes. Commercial documents are excluded from the Community sample download.

`/editions/` states which features are in S++ Community and which in S++ Enterprise
(distributed deployment, transaction engines, QService and the high-performance
central quantum store). `/releases/26.12/` holds the S++ 26.12 "Altair" release notes
(released 2026-12-14, with patches 26.12.1 on 2026-12-14 and 26.12.2 on 2026-12-15).
`/reference/string-operators/` holds the text operator reference. These pages are generated from `site_pages.py`.

- `static/`: maintained HTML, CSS, JavaScript and icons for the public website.
- `../book/en/`: the maintained English manuscript and translation order.
- `../book/en/figures/`: hand-written SVG book figures, published at `/book/figures/`; conventions and the `tools/book_figures.py` check are in its `README.md`.
- `articles/` and `articles.json`: original introductory articles and their titles, summaries, dates and URL slugs.
- `../demos/petstore/` and `../demos/bank-deposit/`: current demo source-language files.
- `dist/`: generated publication; ignored by Git and never maintained separately.

The generator produces `/book/`, a complete printable manuscript, `/sources/`, source-file views with line anchors, original downloads, per-demo ZIP files, canonical HTTPS URLs, `robots.txt` and `sitemap.xml`. Existing public source URL slugs remain compatible with the previous website, while the repository stores demos under their new directory names.

## Build and preview

From the public project root:

```bash
python3 -m venv .venv
.venv/bin/pip install -r website/requirements.txt
.venv/bin/python website/build_book.py
python3 website/check_site.py
python3 tools/check_public_sources.py
python3 -m http.server 18777 --directory website/dist
```

Open <http://localhost:18777/>. No compiler/runtime artifact or deployment credential is required to build the website.

`build_book.py --source /path/to/english-manuscript` can select a different English source directory. Internal chapter links become website URLs; demo references open source views. Supporting references outside the English reading sequence remain identified as repository references. The `/docs` path is intentionally unused to preserve the pre-existing service on the production host.

## Source formatting

`python3 website/format_demo_sources.py` formats the original SPP/APP/PHY/enum files. `--check` verifies stable formatting without edits. It uses four-space indentation, separate statements and continuation lines for long argument lists/expressions, while preserving lexical tokens. Online source views keep these actual source lines; browser automatic wrapping is disabled.

## Publish

Maintain deployment credentials and remote filesystem settings outside this public repository. After building and checking the site:

```bash
SPP_SITE_HOST=user@host \
SPP_SITE_DIRECTORY=/absolute/remote/site/path \
./tools/deploy-website.sh
```

The script uploads static publication files to the selected destination. It does not modify Nginx, Docker, certificates, mail forwarding or other services. Verify live pages and downloads after publishing. CI validates public material on push and pull requests; production publication stays an explicit maintainer action.

## Search discovery

Use Google Search Console to add and verify the URL-prefix property `https://servpp.com/`, submit `sitemap.xml`, and request indexing for the home page and book contents. The generator supplies crawl and canonical settings, page descriptions, sharing metadata, homepage site-name structured data and article structured data. See [the rollout guide](../docs/search-discovery.md) for positioning, verification steps and measurement, and [post drafts](../docs/promotion-copy.md) for owner-approved sharing. These steps do not guarantee indexing or ranking. Ownership verification belongs to the owner's Google account. Owner-supplied public verification files are kept verbatim under `static/`; account credentials remain outside this repository.

## Reserved-rights PDF publications

After building the site, serve `website/dist` at port 18977 and run `NODE_PATH=/path/to/node_modules node tools/export-book-pdf.cjs` with Playwright and Chrome available. This updates the English PDF in `book/exports/`, including copyright notices. Then run `python3 tools/export-book-text.py` to refresh the Markdown and self-contained HTML exports from the same build. The book is published in English only.

## Tutorial and SDK manuals

Public demo Markdown must be English, including nested historical records,
READMEs and contribution instructions. `tools/check_english_demo_docs.py` checks
this boundary before website generation writes output. The public-source checker
also enforces it, so `tools/deploy-website.sh` refuses deployment when Chinese
demo documentation remains. Generated build directories are excluded; the
reserved-rights book retains its separate language and licensing policies.

The guide links to `/tutorial/`, `/sdk/user-guide/` and
`/sdk/technical-services/`. `build_manuals.py` renders the pinned Markdown and
sample sources under `manuals/inputs/`; `manuals/upstream.json` records the exact
upstream revision and SHA-256 of each imported file. These inputs are selected
from the upstream basic-distribution allowlist, with their Apache-2.0 license and
notice preserved. They do not change the reserved-rights book license or expose
commercial implementations.

To update, import only the corresponding allowlisted documents and sample files
from the chosen upstream revision, update the provenance manifest, then run the
normal website build and both publication checks. Do not edit generated pages.
The build rejects changed inputs or unpublished relative documentation links.
The sample ZIP contains original sources and license notices; use it with the
matching SDK source tree. The upstream validation page records upstream runs;
website publication does not claim to rerun those compiler/runtime tests.
