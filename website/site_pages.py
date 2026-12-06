"""Marketing and product pages of the public S++ website, plus the shared header and footer.

Content follows the maintainer's marketing source. Public-safety rules: no customer or bank names,
no legacy program identifiers; claims that are design targets are labelled as such.
"""
from pathlib import Path
import html
import json
import re

BASE = Path(__file__).resolve().parent
CONFIG = json.loads((BASE / 'site_config.json').read_text())
SUPPORT_EMAIL = 'support@servpp.top'
SALES_EMAIL = 'sales@servpp.top'
INVESTORS_EMAIL = 'investors@servpp.top'
GITHUB_BASIC = 'https://github.com/lidonge/spp-basic'
GITHUB_EXAMPLES = 'https://github.com/lidonge/spp-examples'
CARDDEMO_SOURCE = GITHUB_EXAMPLES + '/tree/main/demos/carddemo'
GENAPP_SOURCE = GITHUB_EXAMPLES + '/tree/main/demos/genapp'
EXCHANGE_SOURCE = GITHUB_EXAMPLES + '/tree/main/demos/opex-exchange'

NAV = [
    ('product', '/product/', 'Product'),
    ('conversion', '/conversion/', 'Conversion'),
    ('demos', '/demos/', 'Live demos'),
    ('pricing', '/pricing/', 'Pricing'),
    ('resources', '/resources/', 'Docs'),
    ('investors', '/investors/', 'Investors'),
]


def header(section=None):
    """Shared site header. `section` marks the current navigation entry."""
    links = ''.join(
        f'<a href="{url}"' + (' aria-current="page"' if key == section else '') + f'>{label}</a>'
        for key, url, label in NAV
    )
    return (
        '<a class="skip-link" href="#main-content">Skip to main content</a>'
        '<header class="topbar"><a href="/" class="wordmark" aria-label="S++ home">'
        '<span class="mark">S<span>++</span></span><span class="wordmark-divider"></span>'
        '<span class="wordmark-sub">Core systems, human-reviewable</span></a>'
        f'<nav aria-label="Main navigation">{links}'
        f'<a href="{GITHUB_BASIC}">GitHub</a>'
        '<a class="nav-contact" href="https://platform.servpp.top/login">Platform <span aria-hidden="true">&#8599;</span></a></nav>'
        '<button class="menu-toggle" aria-label="Open menu" aria-expanded="false">Menu <span aria-hidden="true">&#9776;</span></button></header>'
    )


def footer():
    return f'''<footer class="site-footer"><div class="footer-grid">
<div><a href="/" class="footer-logo" aria-label="S++ home">S++</a><p>S++ makes core business systems readable and reviewable by humans again.</p><p>Sales: <a href="mailto:{SALES_EMAIL}">{SALES_EMAIL}</a><br>Support: <a href="mailto:{SUPPORT_EMAIL}">{SUPPORT_EMAIL}</a></p></div>
<div><h2>Product</h2><ul><li><a href="/product/">Language: SPP, APP, PHY</a></li><li><a href="/product/qservice/">QService</a></li><li><a href="/product/testing/">Testing and debugging</a></li><li><a href="/conversion/">Legacy conversion</a></li></ul></div>
<div><h2>Explore</h2><ul><li><a href="/demos/">Live demos</a></li><li><a href="/resources/">Documentation</a></li><li><a href="/book/">The book</a></li><li><a href="/articles/">Articles</a></li><li><a href="/pricing/">Pricing</a></li></ul></div>
<div><h2>Company</h2><ul><li><a href="/investors/">Investors</a></li><li><a href="{GITHUB_BASIC}">Open-source SDK</a></li><li><a href="{GITHUB_EXAMPLES}">Examples repository</a></li><li><a href="https://platform.servpp.top/login">ServPP Platform</a></li></ul></div>
</div><div class="footer-bottom"><span>&copy; <span id="year">2026</span> ServPP, operated by AetherHome LLC</span><span>Demo and website code: MIT. The book: all rights reserved.</span></div></footer>'''


def document(title, description, body, section=None, extra_head=''):
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#0b1f33"><meta name="description" content="{html.escape(description, quote=True)}"><title>{html.escape(title)}</title><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/style.css"><link rel="stylesheet" href="/pro.css"><script src="/site.js" defer></script>{extra_head}</head><body>
<div class="site-shell">{header(section)}
<main id="main-content">{body}</main>
{footer()}</div></body></html>
'''


def apply_chrome(path, section):
    """Give a hand-maintained static page the shared header and footer."""
    text = path.read_text()
    text = re.sub(r'<header class="topbar">.*?</header>', lambda m: header(section), text, count=1, flags=re.S)
    text = re.sub(r'<footer>.*?</footer>', lambda m: footer(), text, count=1, flags=re.S)
    text = text.replace('<link rel="stylesheet" href="/style.css">', '<link rel="stylesheet" href="/style.css"><link rel="stylesheet" href="/pro.css">', 1)
    if '<main' in text and 'id="main-content"' not in text:
        text = text.replace('<main>', '<main id="main-content">', 1)
    path.write_text(text)


# ---------------------------------------------------------------- shared pieces

def demo_buttons(live_url, source_url, live_label, primary=True):
    """Demo links. One config flag (site_config.json: demos_live) turns them all on."""
    if CONFIG['demos_live']:
        cls = 'btn btn-primary' if primary else 'btn btn-dark'
        return (f'<a class="{cls}" href="{live_url}">{live_label}</a>'
                f'<a class="btn btn-outline" href="{source_url}">View the source</a>')
    return ('<span class="btn btn-disabled" role="link" aria-disabled="true">Live demo: coming soon</span>'
            '<span class="btn btn-disabled" role="link" aria-disabled="true">Source: coming soon</span>')


def demo_badge():
    return '<span class="badge badge-live">Live</span>' if CONFIG['demos_live'] else '<span class="badge">Coming soon</span>'


def metrics_table():
    return '''<div class="table-wrap" role="region" aria-label="Measured QService throughput" tabindex="0"><table>
<caption class="sr-only" style="position:absolute;left:-999px">Measured QService throughput by device and batch size</caption>
<thead><tr><th scope="col">Device</th><th scope="col">Batch size</th><th scope="col" class="num">Transactions / s</th><th scope="col" class="num">p50 latency</th></tr></thead>
<tbody>
<tr><th scope="row">8 CPU cores</th><td>small (~2)</td><td class="num">232k</td><td class="num">16 &micro;s</td></tr>
<tr><th scope="row">8 CPU cores</th><td>large (~65k)</td><td class="num">2.35M</td><td class="num">27 ms</td></tr>
<tr><th scope="row">V100S GPU + CPU hybrid</th><td>medium (~256)</td><td class="num">843k</td><td class="num">279 &micro;s</td></tr>
<tr><th scope="row">V100S (2019 GPU)</th><td>large (~65k)</td><td class="num">2.72M</td><td class="num">23 ms</td></tr>
<tr><th scope="row">RX 5700 XT (entry gaming GPU)</th><td>medium</td><td class="num">1.5M</td><td class="num">not reported</td></tr>
</tbody></table></div>
<p class="table-note"><strong>Hardware:</strong> 2&times; AMD EPYC 7571 (Zen 1, 2018, 2.2 GHz), 128 threads, 128 GB RAM, JDK 25, Linux 6.8; the CPU rows use 8 of its cores and the V100S rows add an NVIDIA V100S in the same server. The RX 5700 XT row was measured on a separate machine. Measured on a shared server; results vary by about &plusmn;20%. The bottleneck is QService&rsquo;s input side (host preparation and synchronisation), not the GPU, which is far from saturated. Coordinators scale horizontally. GPUDirect RDMA with persistent kernels would add headroom and has <strong>not</strong> been measured yet.</p>'''


SNIPPET_QUERY = '''repository events
    where (account == account.id and seq > cursor.seq)
    first 50
    using ledger nextEvents;

persist balances insert keys (accountNumber, currencyCode) ...'''

SNIPPET_ROLE = '''take LoanAccount as LoanAccountImage {
    mapsame;
}

atomic calculate stampLoanMaintenance(LoanMaintenance)
    by IssuanceRequest, IssuanceForm, LoanContractAnswer;'''

SNIPPET_QUANTUM = '''A.balance -> B.balance : amount;
A.balance -> T.balance : A.balance;   // amount evaluated server-side at transfer time'''

SNIPPET_PROJECTION = '''take AccountHistory as HistoryLine {
    mapsame;
    debitAmount = direction == DEBIT_MARK ? amount : 0.00;
}'''

SNIPPET_TEST = '''unit test "Zero stock receipt is rejected" for checkStockReceiptQuantity {
    given stockReceiptAgreement { quantity = 0 }
    expect rejected INVALID_QUANTITY;
}'''

SNIPPET_PETSTORE = '''Scenario serial payShopOrder(
    Buyer, Merchant, ShopOrder, PaymentAgreement
) {
    checkBuyerCredential;
    checkPaymentEligibility;
    preparePayment;

    transaction {
        payOrderFunds bounds {
            buyer.wallet: [0, null];
            merchant.cash: [0, null];
        };
        updateShopOrder;
        insertReceipt(paymentAgreement.receipt);
    }
}'''


def code(text, label=None, caption=None):
    out = ''
    if label:
        out += f'<p class="code-label">{html.escape(label)}</p>'
    out += f'<pre class="code" tabindex="0"><code>{html.escape(text)}</code></pre>'
    if caption:
        out += f'<p class="code-cap">{caption}</p>'
    return out


def cta_band(heading='Talk to us about your core systems.', text='Evaluate S++ on a real business flow, or ask how verifiable conversion would work for your legacy estate.'):
    return f'''<section class="band band-dark"><div class="wrap"><h2>{heading}</h2><p class="section-intro">{text}</p>
<div class="btn-row"><a class="btn btn-primary" href="mailto:{SALES_EMAIL}">Email {SALES_EMAIL}</a><a class="btn btn-secondary" href="/demos/">Try the live demos</a></div></section></div>'''.replace('</section></div>', '</div></section>')


# ---------------------------------------------------------------- pages

def home():
    body = f'''
<section class="hero"><div class="wrap">
<div><p class="kicker">S++ &middot; ServPP</p>
<h1>S++ makes core systems human-reviewable again.</h1>
<p class="lead">Business rules live in one place, concise enough for business staff and reviewers to read directly. Technology and deployment sink into lower layers handled by the compiler and open source. The result is ledger-grade performance and legacy conversion you can verify.</p>
<div class="btn-row"><a class="btn btn-primary" href="/product/">Explore the product</a><a class="btn btn-secondary" href="/demos/">See live demos</a></div></div>
<div>{code(SNIPPET_ROLE, 'SPP: role play instead of field copying', 'In a bank loan disbursement, about 190 lines of field-by-field assignment became two mapping lines.')}</div>
</div></section>

<div class="strip"><div class="wrap"><ul><li>Open-source SDK (Apache-2.0)</li><li>Write and run your own S++ for free</li><li>Legacy converted and compared case by case with the original</li></ul></div></div>

<section class="band"><div class="wrap"><p class="kicker">The problem</p><h2>Decades of core logic nobody can review.</h2>
<div class="split"><div><p class="section-intro">Banking and trading systems written in COBOL, C, RPG and Java scatter business logic across programs, stored procedures, middleware configuration and scripts. A single record <code>MOVE</code> becomes dozens of field-by-field lines. Every change ripples, review is manual, migration is risky, and the experts are retiring.</p></div>
<div><p class="section-intro">AI now writes more code than people can read. Without a language that keeps output short and structured, review becomes the bottleneck, and trust in the result erodes.</p></div></div></div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">Three pillars</p><h2>What S++ delivers.</h2>
<div class="grid grid-3">
<article class="card"><span class="num">01</span><h3>A readable business layer</h3><p>Business is written once in SPP: scenarios, atomic services, rules and quantum conservation. Redundancy is treated as a defect that the compiler reports. Storage, interfaces and deployment live in APP and PHY.</p><p><a class="link-arrow" href="/product/">The language</a></p></article>
<article class="card"><span class="num">02</span><h3>Ledger-grade conservation and performance</h3><p>Quantum conservation makes &ldquo;money is never created or lost&rdquo; a system guarantee. Calculations run locally, queries run in parallel, and each scenario commits once. No two-phase commit, no cross-service locks.</p><p><a class="link-arrow" href="/product/qservice/">QService</a></p></article>
<article class="card"><span class="num">03</span><h3>Verifiable legacy conversion</h3><p>The old system is the answer key. Every converted program is compared case by case with the original, differences are classified, and accepted comparisons become an independent S++ test suite.</p><p><a class="link-arrow" href="/conversion/">The conversion method</a></p></article>
</div></div></section>

<section class="band"><div class="wrap"><p class="kicker">Measured</p><h2>Ledger throughput, measured on QService.</h2>
<p class="section-intro">QService is a business-agnostic conservation executor. These are measured results, not projections.</p>
{metrics_table()}
<p class="table-note"><a class="link-arrow" href="/product/qservice/">How QService works</a></p></div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">How it fits together</p><h2>Where business is written is not where it runs.</h2>
<p class="section-intro">The same SPP deploys as a local process, a distributed system or QService parallel spaces without change. The same tests run on every deployment and must agree.</p>
<div class="grid grid-3">
<div class="layer"><span class="tag">SPP</span><h3>Business</h3><p>Scenarios, atomic services, rules, quantum conservation, prefabs. No storage, formats, deployment or display text.</p></div>
<div class="layer"><span class="tag">APP</span><h3>Application</h3><p>Tables and keys, query and write declarations, interface adapters, i18n and formats, execution placement. No business decisions.</p></div>
<div class="layer"><span class="tag">PHY</span><h3>Physical</h3><p>Database, QService, transaction coordinator, environment. No business decisions.</p></div>
</div></div></section>

<section class="band"><div class="wrap"><p class="kicker">Evidence</p><h2>Conversion that has been checked, not promised.</h2>
<div class="grid grid-3">
<div class="card"><div class="stat">~2,700</div><p class="stat-label">difftest cases on AWS CardDemo (COBOL to S++), with 0 differences</p></div>
<div class="card"><div class="stat">~340</div><p class="stat-label">programs merged so far from a bank core system of 4,919 programs and 2.77M effective lines, each compared case by case</p></div>
<div class="card"><div class="stat">129</div><p class="stat-label">commands in 32 scenarios of the open-source OPEX exchange, with 17 historical traces reproduced</p></div>
</div><p class="table-note"><a class="link-arrow" href="/conversion/">Method, evidence table and the CardDemo case study</a></p></div></section>

<section class="band band-dark"><div class="wrap"><p class="kicker">Live demos</p><h2>Try it yourself.</h2>
<div class="grid grid-3">
<div class="card" style="background:#13324f;border-color:#2c5273"><h3>AWS CardDemo, converted from COBOL to S++ {demo_badge()}</h3><p>The public AWS credit-card sample, converted program by program and runnable in your browser.</p><p><a class="link-arrow" href="/demos/#carddemo">Details</a></p></div>
<div class="card" style="background:#13324f;border-color:#2c5273"><h3>IBM GENAPP insurance sample, converted from COBOL to S++ {demo_badge()}</h3><p>The public IBM CICS insurance sample: customers and motor, endowment, house and commercial policies, runnable in your browser.</p><p><a class="link-arrow" href="/demos/#genapp">Details</a></p></div>
<div class="card" style="background:#13324f;border-color:#2c5273"><h3>A super exchange on your personal desktop {demo_badge()}</h3><p>A working exchange on one desktop machine, built on QService.</p><p><a class="link-arrow" href="/demos/#exchange">Details</a></p></div>
</div></div></section>

<section class="band"><div class="wrap"><div class="split">
<div id="pricing"><p class="kicker">Pricing</p><h2>Free to write and run your own S++.</h2><p>Writing your own S++ is free: write, compile, generate, test and run in production with no metering. The open-source base edition is complete. Revenue comes mainly from conversion, then deployment entitlements and official services.</p><p>Platform registration is open; paid plans cannot be purchased yet. Open-source tools and documentation remain available without registration.</p><div class="btn-row"><a class="btn btn-dark" href="/pricing/">See pricing and plans</a></div></div>
<div id="investors"><p class="kicker">Investors</p><h2>Open to investment and strategic partnership.</h2><p>We are looking for partners who share the goal of making core systems reviewable, and who can help us scale conversion delivery and the high-performance QService edition.</p><div class="btn-row"><a class="btn btn-outline" href="/investors/">Investor information</a></div></div>
</div></div></section>
{cta_band()}
'''
    return document('S++ (ServPP): core systems that humans can review again',
                    'S++ (ServPP) keeps business rules in one concise, reviewable layer, delivers ledger-grade performance with quantum conservation, and converts legacy COBOL, C, RPG and Java verifiably.',
                    body)


def product():
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Product</p><h1>One concise business language. Technology underneath.</h1>
<p class="lead">S++ is made of three layers, a ledger-grade execution service called QService, and a test and debugging toolchain built around business language.</p>
<ul class="toc-list" style="margin-top:24px"><li><a href="#language">Language</a></li><li><a href="#redundancy">No redundancy</a></li><li><a href="#queries">Queries and writes</a></li><li><a href="#roles">Role play</a></li><li><a href="#quantum">Quantum conservation</a></li><li><a href="#i18n">i18n</a></li><li><a href="/product/qservice/">QService</a></li><li><a href="/product/testing/">Testing and debugging</a></li></ul></div></section>

<section class="band" id="language"><div class="wrap"><p class="kicker">Language</p><h2>SPP, APP and PHY.</h2>
<p class="section-intro">Each layer has one job. Business decisions are made in exactly one place.</p>
<div class="grid grid-3">
<div class="layer"><span class="tag">SPP</span><h3>Business</h3><p>Scenarios, atomic services, rules, quantum conservation and prefabs. It contains no storage, format, deployment or display text.</p></div>
<div class="layer"><span class="tag">APP</span><h3>Application</h3><p>Tables and keys, query and write declarations, interface adapters, i18n and formats, and execution placement. It makes no business decisions.</p></div>
<div class="layer"><span class="tag">PHY</span><h3>Physical</h3><p>Database, QService, transaction coordinator and environment. It makes no business decisions.</p></div>
</div>
<div class="split" style="margin-top:36px"><div><h3>A scenario reads like a business sequence</h3><p>A scenario lists its participants, calls checks, calculations and updates in business order, and marks the transaction boundary in the source. Only the front end calls scenarios. Scenarios compose atomic services. There are no queries in loops and no bare database operations.</p></div>
<div>{code(SNIPPET_PETSTORE, 'SPP: payShopOrder (Petstore demo)', 'Illustrative excerpt; omitted preparation and lookup steps are in the demo source.')}</div></div></div></section>

<section class="band band-white" id="redundancy"><div class="wrap"><p class="kicker">Concision</p><h2>Redundancy is a defect.</h2>
<p class="section-intro">S++ exists so that humans can review core systems again, so the compiler treats repetition as an error to report. Built-in checks and <code>--strict</code> mode flag problems such as <code>SPP_REDUNDANT_FIELD_COPY</code>, raised for five or more same-name field copies.</p></div></section>

<section class="band" id="queries"><div class="wrap"><p class="kicker">Data access</p><h2>Declarative queries and writes.</h2>
<div class="split"><div><p>Queries are logical conditions over named parameters, never loops. The compiler therefore knows every read in a scenario and can issue them in parallel. Writes are declared with their keys. Only index-backed conditions are allowed, so a query that would scan a table does not compile.</p></div>
<div>{code(SNIPPET_QUERY, 'APP: query and write declarations')}</div></div></div></section>

<section class="band band-white" id="roles"><div class="wrap"><p class="kicker">Roles</p><h2>Role play instead of field copying.</h2>
<div class="split"><div><p><code>take ... as ... {{ mapsame; }}</code> lets one record play another role. Before-image saving and reversal restore work through two-way roles. Partial updates name only the roles involved. Output projections state just the fields that differ.</p></div>
<div>{code(SNIPPET_PROJECTION, 'SPP: output projection')}</div></div></div></section>

<section class="band" id="quantum"><div class="wrap"><p class="kicker">Conservation</p><h2>Quantum conservation is a language element.</h2>
<div class="split"><div><p>A transfer is written as an arrow between two positions. Every commit conserves its legs, and totals are checked at runtime and in every test. Amounts that depend on a balance are evaluated server-side at transfer time, so there is no read-then-transfer race. Prefab pure functions are published by content hash and can execute inside QService next to the data.</p><p><a class="link-arrow" href="/product/qservice/">How QService executes this</a></p></div>
<div>{code(SNIPPET_QUANTUM, 'SPP: quantum transfers')}</div></div></div></section>

<section class="band band-white" id="i18n"><div class="wrap"><p class="kicker">Internationalisation</p><h2>The business layer speaks only in identifiers.</h2>
<p class="section-intro">The business layer emits semantic identifiers. Texts, templates and formats live in APP. The compiler reports a missing template, placeholder or key as an error.</p></div></section>

<section class="band" id="deployment"><div class="wrap"><p class="kicker">Deployment and execution</p><h2>The same SPP runs wherever you need it.</h2>
<p class="section-intro">Deploy as LOCAL, distributed, or QService parallel spaces, with the SPP unchanged. The same tests run on every deployment and must agree, and traces are comparable across deployments. Rules can be pushed down to QService, to the database (compiled to SQL), to stream processing, to gateways, or to GPU batch.</p>
<p class="section-intro">The technical layer uses mature open source for storage, coordination and saga compensation. The SDK writes only thin adapters.</p>
<div class="btn-row"><a class="btn btn-dark" href="/product/qservice/">QService</a><a class="btn btn-outline" href="/product/testing/">Testing and debugging</a><a class="btn btn-outline" href="/book/">Read the book</a></div></div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">Open source SDK</p><h2>Build locally, without an account.</h2>
<p class="section-intro">The compiler, runtime, CLI and editor tooling in the basic SDK are open source under Apache-2.0. Writing and running your own S++ is free.</p>
<div class="btn-row"><a class="btn btn-dark" href="{GITHUB_BASIC}">Get the basic SDK</a><a class="btn btn-outline" href="/resources/">Documentation</a></div></div></section>
{cta_band()}'''
    return document('Product | S++ (ServPP)', 'The S++ language (SPP, APP, PHY), QService and the testing and debugging toolchain: concise, reviewable business logic with ledger-grade execution.', body, 'product')


def qservice():
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Product / QService</p><h1>Ledger-grade performance and reliability, together.</h1>
<p class="lead">QService is a business-agnostic conservation executor: atomic multi-leg conservation, key-ordered pools, hash-deployed prefabs, durable flows and recovery.</p></div></section>

<section class="band"><div class="wrap"><p class="kicker">Reliability</p><h2>Conservation as a system guarantee.</h2>
<p class="section-intro">Traditional ledgers choose between strong consistency (two-phase commit, long locks) and throughput (eventual consistency plus reconciliation). Quantum conservation removes that choice.</p>
<div class="grid grid-2">
<div class="card"><h3>Money is never created or lost</h3><p>All legs of each commit conserve. Totals are checked at runtime and in every test.</p></div>
<div class="card"><h3>No double debit</h3><p>Retries return the first result by request key. Balance-dependent amounts are evaluated server-side at transfer time, which removes read-then-transfer races.</p></div>
<div class="card"><h3>Deployment does not change semantics</h3><p>A local transaction, a distributed transaction and QService parallel spaces give identical results.</p></div>
<div class="card"><h3>Parallel-friendly</h3><p>Different accounts commit simultaneously in parallel spaces. Conflicts on one account are handled locally.</p></div>
</div></div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">Performance</p><h2>Many remote hops collapse into one commit.</h2>
<ol class="flow">
<li><strong>Local calculation and validation.</strong> The atomic calculations, checks and requires of a scenario run in one process. The classic &ldquo;validation service, calculation service, posting service&rdquo; chain becomes a single commit.</li>
<li><strong>Parallel queries.</strong> Queries are declarative and never inside loops, so the compiler issues all reads of a scenario in parallel.</li>
<li><strong>One message, one commit.</strong> All conservation moves of a scenario are packed into one atomic command to QService: no two-phase commit and no cross-service locks.</li>
<li><strong>Rule push-down.</strong> Fees and similar rules can execute inside QService next to the data.</li>
</ol></div></section>

<section class="band"><div class="wrap"><p class="kicker">Measured throughput</p><h2>QService, measured.</h2>
{metrics_table()}</div></section>

<section class="band"><div class="wrap"><p class="kicker">See it</p><h2>Run it on one desktop.</h2><p class="section-intro">The OPEX exchange demo runs a working exchange on QService on a single desktop machine.</p><div class="btn-row"><a class="btn btn-dark" href="/demos/#exchange">Exchange demo</a><a class="btn btn-outline" href="/product/">Back to product</a></div></div></section>
{cta_band()}'''
    return document('QService | S++ (ServPP)', 'QService is a business-agnostic conservation executor with measured throughput of millions of transactions per second at medium to large batch sizes and no two-phase commit.', body, 'product')


def testing():
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Product / Testing and debugging</p><h1>Tests in business language. Traces in S++ names.</h1>
<p class="lead">Quality is built into the toolchain: unit and functional tests, difftest against the legacy system, generated tests and mutation analysis, and debugging that speaks the language of the business source.</p></div></section>

<section class="band"><div class="wrap"><p class="kicker">.spptest</p><h2>Tests business staff can read.</h2>
<div class="split"><div><p>A <code>.spptest</code> file states what a service must do in business terms. Conservation is checked in every test, and cross-domain fakes take one line.</p>
<ul><li><strong>White box:</strong> unit tests per atomic service with S++ line and branch coverage.</li><li><strong>Black box:</strong> functional tests, interface tests over real HTTP, and integration tests across deployments.</li></ul></div>
<div>{code(SNIPPET_TEST, 'SPP test: .spptest')}</div></div></div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">Difftest</p><h2>The old system is the answer key.</h2>
<p class="section-intro">Difftest runs the legacy program and the converted S++ on the same cases. Every difference is classified: intentional, converter defect, approved, or environment limit. Accepted difftests convert to <code>.spptest</code>, so a customer&rsquo;s tests no longer depend on the old system.</p></div></section>

<section class="band"><div class="wrap"><p class="kicker">Generated tests</p><h2>Coverage without writing every case.</h2>
<div class="grid grid-3">
<div class="card"><h3>By branch and reject code</h3><p>The SDK generates tests by branch, reject code and quantum boundary.</p></div>
<div class="card"><h3>Interface tests</h3><p>OpenAPI interface tests exercise services over real HTTP.</p></div>
<div class="card"><h3>Mutation analysis</h3><p>Mutation analysis shows whether the suite would notice a wrong rule.</p></div>
</div></div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">Debugging</p><h2>No print statements needed.</h2>
<div class="grid grid-2">
<div class="card"><h3>Structured traces</h3><p>Traces use S++ names: service, branch, failed require, balances before and after, and query keys.</p></div>
<div class="card"><h3>S++ stack traces and breakpoints</h3><p>Stack traces name S++ code. Breakpoints are set on <code>.spp</code> files through JSR-45.</p></div>
<div class="card"><h3>Trace diff</h3><p>Traces are comparable across deployments and against the legacy system. Trace diff finds the first difference.</p></div>
<div class="card"><h3>Same tests everywhere</h3><p>The same tests run on every deployment (local, distributed, QService) and must agree.</p></div>
</div></div></section>
{cta_band()}'''
    return document('Testing and debugging | S++ (ServPP)', 'S++ .spptest business-language tests, difftest against legacy systems, generated tests, mutation analysis, structured traces and JSR-45 debugging.', body, 'product')


def conversion():
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Conversion</p><h1>Convert legacy systems you can verify.</h1>
<p class="lead">Verifiable conversion of COBOL, C, RPG and Java to S++ is our main business. The old system is the answer key. Customer source never leaves the customer&rsquo;s machines.</p></div></section>

<section class="band"><div class="wrap"><p class="kicker">Method</p><h2>Interface first, then gate every step.</h2>
<ol class="flow">
<li><strong>Interface design.</strong> Participants, roles and interfaces are fixed before any logic is drafted.</li>
<li><strong>Per-section drafting.</strong> Each section of a program is drafted separately, by your own AI agent or the specialised S++ model, with the compiler as the first gate.</li>
<li><strong>Compile and difftest gate.</strong> Converted code must compile and agree with the original on the same cases.</li>
<li><strong>Classified acceptance.</strong> Every difference is classified as intentional, converter defect, approved, or environment limit, and acceptance is by signed result.</li>
</ol>
<p class="section-intro" style="margin-top:24px">The deliverable is S++ code plus a <code>.spptest</code> suite, maintainable without the old system.</p></div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">Evidence</p><h2>Results to date.</h2>
<div class="table-wrap" role="region" aria-label="Conversion evidence" tabindex="0"><table>
<thead><tr><th scope="col">Source system</th><th scope="col">Language</th><th scope="col">Result</th></tr></thead>
<tbody>
<tr><th scope="row">A bank core system</th><td>COBOL</td><td>4,919 programs and 2.77M effective lines; about 340 programs converted and merged so far, each compared case by case with the original.</td></tr>
<tr><th scope="row">OPEX open-source exchange</th><td>Kotlin / JVM</td><td>32 scenarios and 129 commands; 17 historical traces reproduced.</td></tr>
<tr><th scope="row">AWS CardDemo (public sample, Apache-2.0)</th><td>COBOL (batch, CICS online, Db2)</td><td>34 programs converted (three IMS programs as specifications only); 2,693 difftest cases with 0 differences; 3,481 exported <code>.spptest</code> tests pass on S++.</td></tr>
<tr><th scope="row">IBM GENAPP insurance sample</th><td>COBOL (CICS, Db2)</td><td>All 31 programs converted; 746 compared operations (714 cases and four 8-step lifecycles) with 0 differences; 842 exported <code>.spptest</code> tests pass on S++. <a href="/demos/#genapp">Live demo</a>.</td></tr>
</tbody></table></div></div></section>

<section class="band" id="carddemo"><div class="wrap"><p class="kicker">Case study</p><h2>AWS CardDemo, converted from COBOL to S++.</h2>
<div class="split"><div><p>CardDemo is a public credit-card sample from AWS (Apache-2.0) with batch jobs, CICS online transactions and Db2 data. We converted every program that can be converted, then compared each against the COBOL original on about 2,700 difftest cases. There were 0 differences. All cases were then replayed as <code>.spptest</code> tests on S++, so the converted system can be maintained without the COBOL.</p>
<div class="btn-row">{demo_buttons('/demo/carddemo/', CARDDEMO_SOURCE, 'Try the live demo', primary=False)}</div></div>
<div><div class="notice"><p>The demo and its source are published in the public repository. The method is the same one we apply to private systems, which stay on the customer&rsquo;s own machines.</p></div></div></div></div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">Product</p><h2>SDK, Platform and your own AI agent.</h2>
<div class="grid grid-3">
<div class="card"><h3>SDK</h3><p>Open-source compiler, runtime and test tools, plus a local executor delivered as an MCP server that parses, difftests, checks and signs results.</p></div>
<div class="card"><h3>Platform</h3><p>Step-by-step instructions, acceptance by signed results, metering and project binding.</p></div>
<div class="card"><h3>Your AI agent</h3><p>Claude Code, Codex, Cursor or another agent supplies the compute. Optional extras: a specialised S++ drafting model and a private appliance.</p></div>
</div></div></section>

<section class="band"><div class="wrap"><p class="kicker">AI and data</p><h2>A specialised model, with tools first.</h2>
<p class="section-intro">AI drafts, and the compiler, difftest and <code>.spptest</code> gates check. Humans review business meaning. A specialised model trained on verified conversions is being trialled as a drafter; its output passes the same gates. Tools come first, the model supplies judgement.</p>
<div class="table-wrap" role="region" aria-label="Specialised model results" tabindex="0"><table>
<thead><tr><th scope="col">Measure</th><th scope="col" class="num">Result</th></tr></thead>
<tbody>
<tr><th scope="row">Paragraph translation, compiles first time (with best-of-N and gates)</th><td class="num">~74%</td></tr>
<tr><th scope="row">Generated test cases that run</th><td class="num">76%</td></tr>
<tr><th scope="row">Branch coverage of generated tests</th><td class="num">75%</td></tr>
<tr><th scope="row">Generated fakes that compile</th><td class="num">63%</td></tr>
<tr><th scope="row">APP declarations from a skeleton generator: fresh flows compiling first time</th><td class="num">22 of 22 (41% for pure model generation)</td></tr>
<tr><th scope="row">Runnable tests after telling the model which inputs a program accepts, without retraining</th><td class="num">36% to 76%</td></tr>
</tbody></table></div>
<p class="table-note">The model is LoRA-tuned on Qwen3-Coder 30B, one capability at a time, and deployed at a 70% gate. Training data with execution-verified labels is licensable and model-agnostic.</p></div></section>
{cta_band('Have a legacy estate to convert?', 'Tell us the language, size and constraints. We will explain how verifiable conversion would run on your own machines.')}'''
    return document('Legacy conversion | S++ (ServPP)', 'Verifiable conversion of COBOL, C, RPG and Java to S++: the old system is the answer key. Evidence, method and the AWS CardDemo case study.', body, 'conversion')


def demos():
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Live demos</p><h1>See S++ running.</h1>
<p class="lead">Three public demos you can try and read: two legacy COBOL samples converted to S++, and an exchange that runs on one desktop machine.</p></div></section>

<section class="band" id="carddemo"><div class="wrap"><p class="kicker">Demo 1 {demo_badge()}</p><h2>AWS CardDemo converted from COBOL to S++: try it.</h2>
<div class="split"><div><p>The public AWS CardDemo credit-card sample (Apache-2.0): 34 programs converted (12 core batch programs and 22 online flows, including CICS and Db2 access); the three IMS authorization programs are delivered as specifications only. 2,693 difftest cases against the COBOL original show 0 differences, and the exported native <code>.spptest</code> suites (3,481 tests) pass on S++.</p>
<p>Read the converted source alongside the original behaviour, and see what a concise, reviewable business layer looks like for a real card-management application.</p>
<div class="btn-row">{demo_buttons('/demo/carddemo/', CARDDEMO_SOURCE, 'Try CardDemo')}</div></div>
<div class="card"><h3>What you can check</h3><ul><li>Customer, account, card and transaction flows</li><li>Batch and online behaviour in one system</li><li>Business rules written once, in SPP</li><li>The difftest and <code>.spptest</code> evidence</li></ul><p style="margin-top:12px"><a class="link-arrow" href="/conversion/#carddemo">Case study</a></p></div></div></div></section>

<section class="band band-white" id="genapp"><div class="wrap"><p class="kicker">Demo 2 {demo_badge()}</p><h2>IBM GENAPP insurance sample converted from COBOL to S++: try it.</h2>
<div class="split"><div><p>The public IBM CICS General Insurance Application (GENAPP, EPL-2.0): customer and policy transactions over CICS, Db2 and VSAM. All 31 programs are converted. 714 independent cases and four 8-step lifecycles, 746 operations in all, were compared with the COBOL original and show 0 differences.</p>
<p>Add a customer, then add, inquire, update and delete motor, endowment, house and commercial policies. The Source tab shows the original COBOL beside the S++, and a summary counts COBOL lines against S++ business lines, with APP and PHY binding counted separately.</p>
<div class="btn-row">{demo_buttons('/demo/genapp/', GENAPP_SOURCE, 'Try GENAPP')}</div></div>
<div class="card"><h3>What you can check</h3><ul><li>Customer and four kinds of insurance policy</li><li>Add, inquire, update and delete in one system</li><li>COBOL and S++ side by side, program by program</li><li>The comparison results, in the repository</li></ul></div></div></div></section>

<section class="band" id="exchange"><div class="wrap"><p class="kicker">Demo 3 {demo_badge()}</p><h2>A super exchange on your personal desktop</h2>
<div class="split"><div><p>A working exchange, built on QService, runs on one desktop machine. It is based on the ongoing translation of the open-source OPEX exchange (Kotlin/JVM) into S++: the trading core (32 scenarios, 129 commands, 17 historical traces reproduced) is translated and verified; much of OPEX&rsquo;s wider API is not translated yet.</p>
<p>QService has been measured at millions of transactions per second at medium to large batch sizes on a CPU or an entry-level GPU (see the <a class="link-arrow" href="/product/qservice/">measured numbers</a>).</p>
<div class="btn-row">{demo_buttons('/demo/exchange/', EXCHANGE_SOURCE, 'Try the exchange')}</div></div>
<div class="card"><h3>Why it matters</h3><ul><li>Matching, wallets and settlement on one machine</li><li>Business rules readable in S++</li><li>Conservation checked on every trade</li><li>Same SPP can scale out on QService</li></ul></div></div></div></section>

<section class="band"><div class="wrap"><p class="kicker">More examples</p><h2>Petstore and deposit transactions.</h2>
<p class="section-intro">The original examples remain available: an end-to-end commerce journey and bank-deposit transactions, with browsable source.</p>
<div class="btn-row"><a class="btn btn-dark" href="/examples/">Examples</a><a class="btn btn-outline" href="/sources/">Browse demo source</a></div></div></section>
{cta_band()}'''
    return document('Live demos | S++ (ServPP)', 'Try AWS CardDemo and IBM GENAPP converted from COBOL to S++, and an exchange that runs on a single desktop machine, built on QService.', body, 'demos')


def investors():
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Investors</p><h1>Open to investment and strategic partnership.</h1>
<p class="lead">We are building the way core systems get written, reviewed and migrated. If that matters to you, we would like to talk.</p></div></section>

<section class="band"><div class="wrap prose"><p class="kicker">Opportunity</p><h2>Why S++.</h2>
<p>Core banking and trading systems are decades old, hard to review and hard to migrate. AI makes code cheaper to write but not easier to trust. S++ offers a concise language humans can review, ledger-grade performance through quantum conservation, and conversion that is verified against the old system.</p>
<h2>Use of funds, by direction</h2>
<ul><li><strong>Conversion delivery capacity:</strong> more legacy languages and runtimes.</li><li><strong>The specialised model and training data.</strong></li><li><strong>QService high-performance edition.</strong></li><li><strong>Go-to-market overseas.</strong></li></ul>
<h2>Get in touch</h2>
<p>Write to <a class="link-arrow" href="mailto:{INVESTORS_EMAIL}">{INVESTORS_EMAIL}</a>. Tell us who you are and what you would like to explore.</p>
<div class="btn-row"><a class="btn btn-dark" href="mailto:{INVESTORS_EMAIL}?subject=S%2B%2B%20investment%20and%20partnership">Contact us</a><a class="btn btn-outline" href="/conversion/">Read the evidence</a></div></div></section>'''
    return document('Investors | S++ (ServPP)', 'S++ is open to investment and strategic partnership. Directions for use of funds and how to contact us.', body, 'investors')


def resources():
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Documentation</p><h1>Learn S++.</h1>
<p class="lead">Read the book, follow the tutorial, browse the SDK manuals and demo source, or start with the articles.</p></div></section>

<section class="band"><div class="wrap"><div class="grid grid-3">
<article class="card"><h3>The book</h3><p>The English edition on business modeling, language mechanisms and engineering practice. Publicly readable, all rights reserved.</p><p><a class="link-arrow" href="/book/">Read the book</a> &middot; <a class="link-arrow" href="/book/complete-manuscript/">Complete text</a></p></article>
<article class="card"><h3>Tutorial and SDK manuals</h3><p>A first scenario, persistence and custom services, technical services and the SDK user guide.</p><p><a class="link-arrow" href="/tutorial/">Tutorial</a> &middot; <a class="link-arrow" href="/sdk/user-guide/">SDK user guide</a> &middot; <a class="link-arrow" href="/sdk/technical-services/">Technical services</a></p></article>
<article class="card"><h3>Language guide</h3><p>How SPP, APP and PHY separate business from realization, with working excerpts.</p><p><a class="link-arrow" href="/guide/">Guide</a></p></article>
<article class="card"><h3>Articles</h3><p>Practical introductions and release notes for the SDK and QService.</p><p><a class="link-arrow" href="/articles/">All articles</a></p></article>
<article class="card"><h3>Examples and source</h3><p>Petstore and bank-deposit examples, with online source browsing and ZIP downloads.</p><p><a class="link-arrow" href="/examples/">Examples</a> &middot; <a class="link-arrow" href="/sources/">Source browser</a></p></article>
<article class="card"><h3>Code</h3><p>The open-source SDK and the public examples repository.</p><p><a class="link-arrow" href="{GITHUB_BASIC}">spp-basic</a> &middot; <a class="link-arrow" href="{GITHUB_EXAMPLES}">spp-examples</a></p></article>
</div></div></section>
{cta_band('Questions?', 'Write to us and we will point you to the right material.')}'''
    return document('Documentation | S++ (ServPP)', 'Documentation for S++ (ServPP): the book, tutorial, SDK manuals, articles, examples and source.', body, 'resources')


PAGES = {
    '/': home,
    '/product/': product,
    '/product/qservice/': qservice,
    '/product/testing/': testing,
    '/conversion/': conversion,
    '/demos/': demos,
    '/investors/': investors,
    '/resources/': resources,
}


def build_site_pages(output):
    for url, render in PAGES.items():
        target = output / url.lstrip('/') / 'index.html'
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(), encoding='utf-8')
    for static_page, section in [('examples/index.html', 'demos'), ('guide/index.html', 'resources')]:
        page = output / static_page
        if page.exists():
            apply_chrome(page, section)
    print(f'Built {len(PAGES)} site pages (demos_live={CONFIG["demos_live"]})')
