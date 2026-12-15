"""Render the wallet tutorial and package the exact source files it shows."""
import html
import re
import zipfile

import markdown

from site_pages import header


ROUTE = '/tutorial/30-minutes/'
DOWNLOAD = '/tutorial/downloads/wallet-30min.zip'
LESSONS = (
    ('model.md', '', 'Model the wallet'),
    ('transfer.md', 'transfer/', 'Transfer and query'),
    ('run.md', 'run/', 'Wire and test'),
)
SOURCES = (
    'src/model.spp',
    'src/transfer.spp',
    'src/balance.spp',
    'src/wallet.app',
    'src/wallet.phy',
    'tests/wallet.spptest',
    'tests/edge-cases.spptest',
)


def build_wallet_tutorial(base, output):
    project = base.parent / 'examples/tutorial-30min'

    def include(match):
        name = match[1]
        if name not in SOURCES:
            raise ValueError(f'Unknown wallet tutorial source: {name}')
        source = (project / name).read_text(encoding='utf-8').rstrip('\n')
        return f'```{name.rsplit(".", 1)[-1]}\n{source}\n```'

    for index, (filename, slug, _) in enumerate(LESSONS):
        url = ROUTE + slug
        lesson = (base / 'tutorial-30min' / filename).read_text(encoding='utf-8')
        title = lesson.splitlines()[0].removeprefix('# ')
        body = markdown.markdown(re.sub(r'^\{\{ source: (.+) \}\}$', include, lesson, flags=re.M),
                                 extensions=['fenced_code', 'toc'])
        nav = ''.join(
            f'<a class="toc-link" href="{ROUTE}{part}"'
            + (' aria-current="page"' if part == slug else '') + f'>{label}</a>'
            for _, part, label in LESSONS
        )
        next_link = ''
        if index + 1 < len(LESSONS):
            _, next_slug, next_label = LESSONS[index + 1]
            next_link = f'<p><a class="link-arrow" href="{ROUTE}{next_slug}">{next_label}</a></p>'
        document = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)} | S++ wallet tutorial</title>
<meta name="description" content="Build and test a wallet ledger with S++ Community in 30 minutes.">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/style.css">
<link rel="stylesheet" href="/pro.css"><link rel="stylesheet" href="/book.css"><script src="/site.js" defer></script>
</head><body class="book-page">{header('guide')}
<div class="book-layout"><aside class="book-sidebar"><details class="book-toc" open>
<summary>Wallet tutorial</summary><nav aria-label="Wallet lessons">{nav}
<a class="book-index" href="{DOWNLOAD}">Download the wallet project</a></nav></details></aside>
<main id="main-content"><article class="book-article">{body}{next_link}</article>
<footer class="book-footer"><a href="/guide/">Developer guide</a><a href="/tutorial/">SDK tutorial</a></footer>
</main></div></body></html>'''
        target = output / url.strip('/') / 'index.html'
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(document, encoding='utf-8')

    archive_path = output / DOWNLOAD.lstrip('/')
    archive_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive_path, 'w', zipfile.ZIP_DEFLATED) as archive:
        for name in ('README.md', *SOURCES):
            archive.write(project / name, f'tutorial-30min/{name}')
        archive.write(base.parent / 'LICENSE', 'tutorial-30min/LICENSE')
