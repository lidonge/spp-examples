#!/usr/bin/env python3
"""Check generated static pages for missing local files and fragment targets."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import json
import re
import sys


ARCHIVED_DEMO_DOCUMENTS = {
    'petstore/docs/technical-services.md',
    'petstore/docs/reservation-failure-handling.md',
    'petstore/docs/regression-2026-10-12-conserved-transfers.md',
    'petstore/docs/quantum-opening-recovery.md',
    'petstore/docs/known-issues.md',
    'bank-deposit/docs/latest-refactoring-verification.md',
    'bank-deposit/docs/web-workbench.md',
    'bank-deposit/docs/completion-audit.md',
    'bank-deposit/docs/legacy-entry-migration.md',
    'bank-deposit/docs/known-issues-latest.md',
    'bank-deposit/docs/source-map.md',
    'petstore/docs/transaction-boundary-audit.md',
}
ALLOWED_GITHUB_PATHS = {
    '/lidonge/spp-basic',
    '/lidonge/spp-basic/releases/tag/26.12.5',
    '/lidonge/spp-basic/releases/latest/download/spp-tools-basic-0.1.5.vsix',
    '/lidonge/spp-basic/tree/main/examples',
    '/lidonge/spp-basic/blob/main/docs/reference/app-performance-keys.md',
    '/lidonge/spp-examples',
    '/lidonge/spp-credit-card',
    '/lidonge/spp-credit-card/blob/914615d02aac5c076472d505986f38399e97aa97/README.md',
    '/lidonge/spp-credit-card/blob/main/docs/bian-mapping.md',
    '/lidonge/spp-credit-card/blob/main/docs/coverage-matrix.md',
    '/bian-official/public',
    '/lidonge/spp-exchange',
    '/lidonge/spp-examples/tree/main/demos/carddemo',
    '/lidonge/spp-examples/tree/main/demos/genapp',
    '/lidonge/spp-examples/tree/main/demos/opex-exchange',
    '/lidonge/spp-examples/tree/main/demos/fineract',
    '/lidonge/spp-examples/tree/main/demos/killbill',
    '/lidonge/spp-examples/tree/main/demos/formance',
    '/lidonge/spp-examples/tree/main/demos/eshop',
    '/lidonge/spp-examples/tree/main/demos/ofbiz-bom',
    '/lidonge/spp-examples/tree/main/demos/solidus',
    '/lidonge/spp-examples/tree/main/demos/hyperswitch',
    '/lidonge/spp-examples/tree/main/demos/cbox-tax',
    '/lidonge/spp-examples/tree/main/demos/kamra-pms',
    '/lidonge/spp-examples/tree/main/demos/loyaltyos',
    '/lidonge/spp-examples/tree/main/demos/claimpilot',
    # Public source and evidence referenced by the walkthroughs.
    '/lidonge/spp-examples/blob/main/demos/petstore/docs/running-demo.md',
    '/lidonge/spp-examples/blob/main/demos/bank-deposit/docs/running-demo.md',
    '/lidonge/spp-examples/blob/main/demos/bank-deposit/docs/validation-guide.md',
    '/lidonge/spp-examples/blob/main/demos/eshop/spp/ordering.spp',
    '/lidonge/spp-examples/blob/main/demos/eshop/evidence/difftest.txt',
    '/lidonge/spp-examples/blob/main/demos/formance/spp/ledger.spp',
    '/lidonge/spp-examples/blob/main/demos/formance/evidence/grid-difftest.txt',
    '/lidonge/spp-examples/blob/main/demos/ofbiz-bom/spp/bom.spp',
    '/lidonge/spp-examples/blob/main/demos/ofbiz-bom/evidence/difftest.txt',
    # Upstream sources of the converted public samples (attribution).
    '/cicsdev/cics-genapp',
    '/opexdev/core',
    # Upstream projects of the open-source slices on the performance and test data page (attribution).
    '/apache/fineract',
    '/killbill/killbill',
    '/formancehq/ledger',
    '/formancehq/numscript',
    '/dotnet/eShop',
    '/apache/ofbiz-framework',
    '/solidusio/solidus',
    '/juspay/hyperswitch',
    '/cboxdk/laravel-tax',
    '/Kamra-PMS/kamra-pms',
    '/jvillatox/loyaltyos',
    '/dkunall/claimpilot',
    '/cabberley/tariff-core',
    '/openboxes/openboxes',
} | {
    '/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/' + document
    for document in ARCHIVED_DEMO_DOCUMENTS
} | {
    '/lidonge/spp-credit-card/blob/321e4cebfbd6f5d787a21397de0f10647423f161/' + document
    for document in ('README.md', 'spp/tests/cardjourney.spptest',
                     'spp/src/cardauth/model.spp', 'spp/src/cardledger/model.spp',
                     'spp/src/cardpayment/model.spp')
}
# Exact public source and test records cited by the industry pages.
ALLOWED_GITHUB_PATHS |= {
    '/lidonge/spp-examples/blob/f0ed5cc6082b26da06bd3b2b27a371cc03d9995f/' + path
    for path in (
        'demos/solidus/spp/solidus.spp',
        'demos/solidus/evidence/difftest.txt',
        'demos/genapp/spp/LGAPOL01.spp',
        'demos/genapp/README.md',
        'demos/tariff-core/spp/tariff.spp',
        'demos/tariff-core/evidence/difftest.log',
        'demos/openboxes-stock/spp/stock.spp',
        'demos/openboxes-stock/evidence/difftest.txt',
        'demos/killbill/spp/billing.spp',
        'demos/killbill/evidence/difftest.txt',
        'demos/formance/session/src/ledger-postings.spp',
        'demos/formance/README.md',
    )
}
ALLOWED_GITHUB_PATHS |= {'/lidonge/spp-examples/tree/main/demos/' + _name
                         for _name in json.loads((Path(__file__).resolve().parent.parent / 'demos' / 'facts.json').read_text())['demos']}
# Live demos are deployed separately from this build; their routes are not expected in dist.
EXTERNAL_ROUTES = ('/demo/',)
MEDIA_FILE = re.compile('/media/(?:' + '|'.join(re.escape(v['id']) for s in json.loads((Path(__file__).resolve().parent / 'videos.json').read_text()) for v in s['items']) + r')\.(?:mp4|jpg|vtt)')
FORBIDDEN = re.compile(r'XBOD|CBOD', re.I)
POLICY_ROUTES = ('/pricing/', '/terms/', '/privacy/', '/refund/')
SUPPORT_LINK = 'mailto:support@servpp.com'


class Links(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids, self.targets = set(), []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.add(attrs['id'])
        for attr in ('href', 'src'):
            if attrs.get(attr):
                self.targets.append(attrs[attr])


root = Path(__file__).resolve().parent / 'dist'
verification_files = {p for p in root.glob('google*.html')
                      if re.fullmatch(r'google[0-9a-f]+\.html', p.name)
                      and p.read_text().strip() == f'google-site-verification: {p.name}'}
pages = {p: Links(p.read_text()) for p in root.rglob('*.html') if p not in verification_files}
errors = []
RELEASE_MODE = '--release' in __import__('sys').argv
checked = 0
for route in POLICY_ROUTES:
    policy_page = root / route.strip('/') / 'index.html'
    if policy_page not in pages:
        errors.append(f'Missing policy page: {route}')
    elif not re.search(r'Last updated: \d{4}-\d{2}-\d{2}', policy_page.read_text()):
        errors.append(f'{route}: missing policy update date')
for page, parsed in pages.items():
    text = page.read_text()
    relative = '/' + page.relative_to(root).as_posix()
    if relative.endswith('index.html'):
        relative = relative[:-len('index.html')]
    canonical = re.findall(r'<link rel="canonical" href="([^"]+)"', text)
    if canonical != ['https://servpp.com' + relative]:
        errors.append(f'{page.relative_to(root)}: missing, duplicate or incorrect canonical URL')
    footers = re.findall(r'<footer\b[^>]*>(.*?)</footer>', text, re.S)
    footer_links = Links(''.join(footers)).targets
    for href in (*POLICY_ROUTES, SUPPORT_LINK):
        if href not in footer_links:
            errors.append(f'{relative}: missing footer link {href}')
    for pattern, label in [(r'<title>[^<]+</title>', 'title'),
                           (r'<meta name="description" content="[^"]+"', 'description'),
                           (r'<meta property="og:title" content="[^"]+"', 'sharing title'),
                           (r'<meta property="og:description" content="[^"]+"', 'sharing description')]:
        if len(re.findall(pattern, text)) != 1:
            errors.append(f'{page.relative_to(root)}: expected one nonempty {label}')
    for payload in re.findall(r'<script type="application/ld\+json">(.*?)</script>', text, re.S):
        try:
            data = json.loads(payload)
            if data.get('@type') == 'WebSite' and 'ServPP' not in data.get('alternateName', []):
                errors.append('Homepage structured data must include the ServPP alternate name')
        except ValueError:
            errors.append(f'{page.relative_to(root)}: invalid structured JSON')
    navigation = re.search(r'<nav aria-label="Main navigation">(.*?)</nav>', text, re.S)
    if navigation:
        for destination in ('https://platform.servpp.top/login', 'https://github.com/lidonge/spp-basic'):
            if f'href="{destination}"' not in navigation.group(1):
                errors.append(f'{page.relative_to(root)}: missing platform or basic source navigation')
    if page == root / 'index.html':
        if 'https://github.com/lidonge/spp-examples' not in parsed.targets:
            errors.append('Homepage must link to the public examples repository')
        if 'See the published plans and contact us to confirm availability, pilot scope and billing before you order.' not in text:
            errors.append('Homepage must ask readers to confirm availability, pilot scope and billing')
    if RELEASE_MODE and re.search(r'\{\{[A-Z0-9_]+\}\}', text):
        errors.append(f'{page.relative_to(root)}: unfilled release placeholder {{{{...}}}}')
    if FORBIDDEN.search(text):
        errors.append(f'{page.relative_to(root)}: forbidden word in public page')
    for href in parsed.targets:
        link = urlsplit(href)
        if link.path.startswith(EXTERNAL_ROUTES):
            continue
        if MEDIA_FILE.fullmatch(link.path):
            continue  # self-hosted videos are uploaded to the server's /media/ and are not in git
        if link.hostname and link.hostname.lower() in {'github.com', 'www.github.com', 'raw.githubusercontent.com'}:
            if link.hostname.lower() != 'github.com' or link.path.rstrip('/') not in ALLOWED_GITHUB_PATHS:
                errors.append(f'{page.relative_to(root)}: unapproved GitHub repository link: {href}')
        if link.scheme or link.netloc:
            continue
        if not link.path:
            target = page
        elif link.path.startswith('/'):
            target = root / unquote(link.path).lstrip('/')
        else:
            target = (page.parent / unquote(link.path)).resolve()
        if target.is_dir():
            target = target / 'index.html'
        checked += 1
        if not target.is_file():
            errors.append(f'{page.relative_to(root)}: missing {href}')
        elif link.fragment and target in pages and unquote(link.fragment) not in pages[target].ids:
            errors.append(f'{page.relative_to(root)}: missing fragment {href}')
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))
import demo_facts  # noqa: E402
errors.extend(demo_facts.check())  # every demo README must carry the current fact box
demos_page = root / 'demos' / 'index.html'
if demos_page in pages:
    demos_text = demos_page.read_text()
    for demo in json.loads((Path(__file__).resolve().parent.parent / 'demos' / 'facts.json').read_text())['demos']:
        if f'id="facts-{demo}"' not in demos_text:
            errors.append(f'/demos/: missing S++ at a glance box for {demo}')
else:
    errors.append('Missing /demos/ page')
if errors:
    raise SystemExit('\n'.join(errors))
print(f'Checked {len(pages)} pages and {checked} local links/resources; no missing targets.')
