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
SUPPORT_EMAIL = 'support@servpp.com'
SALES_EMAIL = 'sales@servpp.com'
INVESTORS_EMAIL = 'investors@servpp.com'
GITHUB_BASIC = 'https://github.com/lidonge/spp-basic'
GITHUB_EXAMPLES = 'https://github.com/lidonge/spp-examples'
GITHUB_CREDIT_CARD = 'https://github.com/lidonge/spp-credit-card'
PRIVACY_EMAIL = 'privacy@servpp.top'
BILLING_EMAIL = 'billing@servpp.top'
CARDDEMO_SOURCE = GITHUB_EXAMPLES + '/tree/main/demos/carddemo'
GENAPP_SOURCE = GITHUB_EXAMPLES + '/tree/main/demos/genapp'
EXCHANGE_SOURCE = GITHUB_EXAMPLES + '/tree/main/demos/opex-exchange'

NAV = [
    ('product', '/product/', 'Product'),
    ('conversion', '/conversion/', 'Conversion'),
    ('performance', '/performance/', 'Performance'),
    ('credit-card', '/credit-card/', 'Credit card'),
    ('demos', '/demos/', 'Live demos'),
    ('pricing', '/pricing/', 'Pricing'),
    ('resources', '/resources/', 'Docs'),
    ('get-started', '/get-started/', 'Get started'),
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
<div><h2>Product</h2><ul><li><a href="/product/">Language: SPP, APP, PHY</a></li><li><a href="/product/qservice/">QService</a></li><li><a href="/product/testing/">Testing and debugging</a></li><li><a href="/conversion/">Legacy conversion</a></li><li><a href="/cobol-to-java/">COBOL to Java conversion tool</a></li><li><a href="/ai-legacy-migration/">Legacy code migration using AI</a></li><li><a href="/cics-db2-migration/">CICS to Java migration</a></li><li><a href="/performance/">Performance and test data</a></li><li><a href="/editions/">Community and Enterprise</a></li><li><a href="/credit-card/">Open credit card platform</a></li><li><a href="/releases/26.12/">Release notes: S++ 26.12</a></li></ul></div>
<div><h2>Explore</h2><ul><li><a href="/demos/">Live demos</a></li><li><a href="/resources/">Documentation</a></li><li><a href="/book/">The book</a></li><li><a href="/articles/">Articles</a></li><li><a href="/pricing/">Pricing</a></li><li><a href="/get-started/">Get started</a></li><li><a href="/contact/">Contact</a></li></ul></div>
<div><h2>Company</h2><ul><li><a href="/investors/">Investors</a></li><li><a href="{GITHUB_BASIC}">S++ Community (open source)</a></li><li><a href="{GITHUB_EXAMPLES}">Examples repository</a></li><li><a href="https://platform.servpp.top/login">ServPP Platform</a></li></ul></div>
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

SNIPPET_ROLE = '''// SPP: business service
atomic check checkOrderOwner(Buyer, ShopOrder) {
    require(shopOrder.buyer == buyer,
        RejectionCode.ORDER_NOT_FOUND);
}

// APP: bind the business role to an entity
play Buyer by customer.Person {
    customerNumber = customerNumber;
    name = name;
    email = email;
    address = address;
}'''

SNIPPET_QUANTUM = '''a.balance -> b.balance : amount;
a.balance -> t.balance : a.balance;   // amount evaluated server-side at transfer time'''

SNIPPET_PROJECTION = '''take AccountHistory as HistoryLine {
    mapsame;
    debitAmount = direction == DEBIT_MARK ? amount : 0.00;
}'''

SNIPPET_TEST = '''unit test "Zero stock receipt is rejected" for checkStockReceiptQuantity {
    given stockReceiptAgreement { quantity = 0 }
    expect rejected INVALID_QUANTITY;
}'''

SNIPPET_PETSTORE = '''Scenario payShopOrder(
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
<p class="lead">Business rules live in one place, concise enough for people to review line by line. Machines verify that every unit of value is conserved. QService runs over <a href="#throughput">two million</a> conserving transactions per second at large batch sizes, and legacy COBOL moves over with every program checked against the original. Core systems for the AI era.</p>
<div class="btn-row"><a class="btn btn-primary" href="/product/">Explore the product</a><a class="btn btn-secondary" href="/demos/">See live demos</a></div></div>
<div>{code(SNIPPET_ROLE, 'Petstore: business services use roles', 'The service checks order ownership using the Buyer role. The APP binds Buyer to a Person entity in the customer domain, separately from the business rule.')}</div>
</div></section>

<div class="strip"><div class="wrap"><ul><li>S++ Community: open source (Apache-2.0), full compiler</li><li>Write and run your own S++ for free</li><li>Legacy converted and compared case by case with the original</li></ul></div></div>

<section class="band"><div class="wrap"><p class="kicker">The problem</p><h2>Decades of core logic nobody can review.</h2>
<div class="split"><div><p class="section-intro">Banking and trading systems written in COBOL, C, RPG and Java scatter business logic across programs, stored procedures, middleware configuration and scripts. A single record <code>MOVE</code> becomes dozens of field-by-field lines. Every change ripples, review is manual, migration is risky, and the experts are retiring.</p></div>
<div><p class="section-intro">AI now writes more code than people can read. Without a language that keeps output short and structured, review becomes the bottleneck, and trust in the result erodes.</p></div></div></div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">Four pillars</p><h2>What S++ delivers.</h2>
<div class="grid grid-2">
<article class="card"><span class="num">01</span><h3>A readable business layer</h3><p>Business is written once in SPP: scenarios, atomic services, rules and quantum conservation. Redundancy is treated as a defect that the compiler reports. Storage, interfaces and deployment live in APP and PHY.</p><p><a class="link-arrow" href="/product/">The language</a></p></article>
<article class="card"><span class="num">02</span><h3>Conservation verified by machines</h3><p>Quantum conservation makes &ldquo;value is never created or lost&rdquo; a system guarantee that the compiler and runtime check on every transfer. Calculations run locally, queries run in parallel, and each scenario commits once. No two-phase commit, no cross-service locks.</p><p><a class="link-arrow" href="/product/">The language</a></p></article>
<article class="card"><span class="num">03</span><h3>QService performance</h3><p>QService, part of S++ Enterprise, has been measured at over <a href="#throughput">two million</a> conserving transactions per second at large batch sizes on a 2018 server CPU and on a 2019 GPU. Smaller batches trade throughput for latency; the table states both, with its hardware line.</p><p><a class="link-arrow" href="/product/qservice/">QService</a></p></article>
<article class="card"><span class="num">04</span><h3>Verifiable legacy conversion</h3><p>The old system is the answer key. Every converted program is compared case by case with the original, differences are classified, and accepted comparisons become an independent S++ test suite. COBOL (with CICS, Db2 and JCL) is the proven path; RPG and C are assessed per codebase.</p><p><a class="link-arrow" href="/conversion/">The conversion method</a></p></article>
</div></div></section>

<section class="band" id="throughput"><div class="wrap"><p class="kicker">Measured</p><h2>Ledger throughput, measured on QService.</h2>
<p class="section-intro">QService is a business-agnostic conservation executor, part of S++ Enterprise. These are measured results, not projections.</p>
{metrics_table()}
<p class="table-note"><a class="link-arrow" href="/product/qservice/">How QService works</a></p></div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">How it fits together</p><h2>Where business is written is not where it runs.</h2>
<p class="section-intro">The same SPP deploys as a local process (S++ Community), or as a distributed system or QService parallel spaces (S++ Enterprise), without change. The same tests run on every deployment and must agree. <a class="link-arrow" href="/editions/">Which edition does what</a></p>
<div class="grid grid-3">
<div class="layer"><span class="tag">SPP</span><h3>Business</h3><p>Scenarios, atomic services, rules, quantum conservation, prefabs. No storage, formats, deployment or display text.</p></div>
<div class="layer"><span class="tag">APP</span><h3>Application</h3><p>Tables and keys, query and write declarations, interface adapters, i18n and formats, execution placement. No business decisions.</p></div>
<div class="layer"><span class="tag">PHY</span><h3>Physical</h3><p>Database, QService, transaction coordinator, environment. No business decisions.</p></div>
</div></div></section>

<section class="band"><div class="wrap"><p class="kicker">Evidence</p><h2>Conversion that has been checked, not promised.</h2>
<div class="grid grid-3">
<div class="card"><div class="stat">~2,700</div><p class="stat-label">difftest cases on AWS CardDemo (COBOL to S++), with 0 differences</p></div>
<div class="card"><div class="stat">746</div><p class="stat-label">operations on IBM GENAPP (COBOL, CICS, Db2 to S++), all 31 programs, with 0 differences</p></div>
<div class="card"><div class="stat">93.0%</div><p class="stat-label">of the business REST endpoints of the open-source OPEX exchange verified directly against the original (373 of 401; release 26.12; the 28 remaining endpoints proxy to services absent from the open-source tree)</p></div>
</div><p class="table-note"><a class="link-arrow" href="/conversion/">Method, evidence table and the CardDemo case study</a></p></div></section>

<section class="band"><div class="wrap"><p class="kicker">Open source</p><h2>An open credit card platform, with S++ as the requirement.</h2>
<p class="section-intro">An issuer-side credit card platform mapped to BIAN 14.0, Apache-2.0, native on S++ Community: 16 domain packages, 111 scenarios, 269 native S++ tests.</p>
<div class="btn-row"><a class="btn btn-dark" href="/credit-card/">Open credit card platform</a><a class="btn btn-outline" href="/get-started/">Get started</a></div></div></section>

<section class="band band-dark"><div class="wrap"><p class="kicker">Live demos</p><h2>Try it yourself.</h2>
<div class="grid grid-3">
<div class="card" style="background:#13324f;border-color:#2c5273"><h3>AWS CardDemo, converted from COBOL to S++ {demo_badge()}</h3><p>The public AWS credit-card sample, converted program by program and runnable in your browser.</p><p><a class="link-arrow" href="/demos/#carddemo">Details</a></p></div>
<div class="card" style="background:#13324f;border-color:#2c5273"><h3>IBM GENAPP insurance sample, converted from COBOL to S++ {demo_badge()}</h3><p>The public IBM CICS insurance sample: customers and motor, endowment, house and commercial policies, runnable in your browser.</p><p><a class="link-arrow" href="/demos/#genapp">Details</a></p></div>
<div class="card" style="background:#13324f;border-color:#2c5273"><h3>A super exchange on your personal desktop {demo_badge()}</h3><p>A working exchange on one desktop machine, built on QService.</p><p><a class="link-arrow" href="/demos/#exchange">Details</a></p></div>
</div></div></section>

<section class="band"><div class="wrap"><div class="split">
<div id="pricing"><p class="kicker">Pricing</p><h2>Free to write and run your own S++.</h2><p>Writing your own S++ is free: write, compile, generate, test and run in production with no metering. S++ Community, the open-source edition, is complete for single-process applications and uses the same fully optimised compiler as S++ Enterprise; Enterprise adds distributed deployment, QService and the high-performance central quantum store. Revenue comes mainly from conversion, then deployment entitlements and official services.</p><p>Platform registration is open; paid plans cannot be purchased yet. Open-source tools and documentation remain available without registration.</p><div class="btn-row"><a class="btn btn-dark" href="/pricing/">See pricing and plans</a></div></div>
<div id="investors"><p class="kicker">Investors</p><h2>Business software for the AI era.</h2><p>S++ is a programming language for business rules, designed to make business logic easier to express, review, test and change across industries. AI can assist with drafting; people remain responsible for approval. Conservation and QService provide distinctive capabilities for systems that move value, while open-source adoption, enterprise software and modernization offer three paths to commercialization.</p><div class="btn-row"><a class="btn btn-outline" href="/investors/">Investor information</a></div></div>
</div></div></section>
{cta_band()}
'''
    return document('S++ (ServPP): core systems that humans can review again',
                    'S++ (ServPP) keeps business rules in one concise, reviewable layer, delivers ledger-grade performance with quantum conservation, and converts legacy COBOL, C, RPG and Java verifiably.',
                    body)


def product():
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Product</p><h1>One concise business language. Technology underneath.</h1>
<p class="lead">S++ is made of three layers, a ledger-grade execution service called QService, and a test and debugging toolchain built around business language: code people can review, conservation machines verify, and throughput measured at over <a href="/#throughput">two million</a> conserving transactions per second at large batch sizes.</p>
<ul class="toc-list" style="margin-top:24px"><li><a href="#language">Language</a></li><li><a href="#redundancy">No redundancy</a></li><li><a href="#queries">Queries and writes</a></li><li><a href="#roles">Role play</a></li><li><a href="#quantum">Quantum conservation</a></li><li><a href="#i18n">i18n</a></li><li><a href="#targets">Emit targets</a></li><li><a href="#editions">Editions</a></li><li><a href="/product/qservice/">QService</a></li><li><a href="/product/testing/">Testing and debugging</a></li></ul></div></section>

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
<p class="section-intro">Deploy as LOCAL (S++ Community), or distributed or as QService parallel spaces (S++ Enterprise), with the SPP unchanged. The same tests run on every deployment and must agree, and traces are comparable across deployments. Rules can be pushed down to QService, to the database (compiled to SQL), to stream processing, to gateways, or to GPU batch.</p>
<p class="section-intro">The technical layer uses mature open source for storage, coordination and saga compensation. The SDK writes only thin adapters.</p>
<div class="btn-row"><a class="btn btn-dark" href="/product/qservice/">QService</a><a class="btn btn-outline" href="/product/testing/">Testing and debugging</a><a class="btn btn-outline" href="/credit-card/">Open credit card platform</a><a class="btn btn-outline" href="/book/">Read the book</a></div></div></section>

<section class="band" id="targets"><div class="wrap"><p class="kicker">Emit targets</p><h2>S++ is the source. Spring Boot and TypeScript are targets.</h2>
<p class="section-intro">The same SPP, APP and PHY build for three runtimes. The emitted projects are ordinary code in a widely used stack and need no S++ runtime library, so leaving S++ is always possible. Rules still change in the S++ source, never in the generated files.</p>
<div class="table-wrap" role="region" aria-label="Emit targets" tabindex="0"><table>
<thead><tr><th scope="col">Target</th><th scope="col">Command</th><th scope="col">Emitted project</th></tr></thead>
<tbody>
<tr><th scope="row">Native S++ Community runtime</th><td>Maven build</td><td>The generated Java application used by the demos</td></tr>
<tr><th scope="row">Spring Boot and MyBatis</th><td><code>spp build --target spring-mybatis</code></td><td>Spring Boot 3.5, MyBatis and Java 21: controllers, services, mapper XML, schema, OpenAPI and JUnit tests translated from your <code>.spptest</code> files</td></tr>
<tr><th scope="row">TypeScript on NestJS and Kysely</th><td><code>spp build --target ts-nest</code></td><td>Node 22 on PostgreSQL 16: Nest controllers and services, typed Kysely repositories, schema and Vitest tests</td></tr>
</tbody></table></div>
<p class="table-note">Both emit targets run in one process with LOCAL transactions on one database; a construct a target cannot express yet is a build error that names it. Distributed deployment is S++ Enterprise and is never a silent fallback. The open <a class="link-arrow" href="/credit-card/">credit card platform</a> runs its 269 tests on the native runtime and on both targets.</p>
<div class="btn-row"><a class="btn btn-outline" href="/book/">Read the book (Chapter 22, Appendix H)</a></div></div></section>

<section class="band band-white" id="editions"><div class="wrap"><p class="kicker">Editions</p><h2>S++ Community and S++ Enterprise.</h2>
<p class="section-intro">S++ Community is open source under Apache-2.0: the full compiler, the single-process runtime, the CLI and editor tooling, and the public extension interfaces. Writing and running your own S++ is free, without an account. S++ Enterprise adds what a multi-process or very high-volume deployment needs.</p>
{editions_table()}
<div class="btn-row"><a class="btn btn-dark" href="{GITHUB_BASIC}">Get S++ Community</a><a class="btn btn-outline" href="/editions/">Compare the editions</a><a class="btn btn-outline" href="/resources/">Documentation</a></div></div></section>
{cta_band()}'''
    return document('Product | S++ (ServPP)', 'The S++ language (SPP, APP, PHY), QService and the testing and debugging toolchain: concise, reviewable business logic with ledger-grade execution.', body, 'product')


def qservice():
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Product / QService</p><h1>Ledger-grade performance and reliability, together.</h1>
<p class="lead">QService is a business-agnostic conservation executor: atomic multi-leg conservation, key-ordered pools, hash-deployed prefabs, an asynchronous flow written by the coordinator (shipped to a standby coordinator) and recovery. QService is part of S++ Enterprise, the commercial edition. It has been measured at over <a href="#measured">two million</a> conserving transactions per second at large batch sizes; smaller batches give lower throughput and lower latency.</p></div></section>

<section class="band"><div class="wrap"><p class="kicker">Reliability</p><h2>Conservation as a system guarantee.</h2>
<p class="section-intro">Traditional ledgers choose between strong consistency (two-phase commit, long locks) and throughput (eventual consistency plus after-the-fact repair). Quantum conservation removes that choice.</p>
<div class="grid grid-2">
<div class="card"><h3>Money is never created or lost</h3><p>All legs of each commit conserve. Totals are checked at runtime and in every test.</p></div>
<div class="card"><h3>No double debit</h3><p>Retries return the first result by request key. Balance-dependent amounts are evaluated server-side at transfer time, which removes read-then-transfer races.</p></div>
<div class="card"><h3>Deployment does not change semantics</h3><p>A local transaction (S++ Community), a distributed transaction and QService parallel spaces (S++ Enterprise) give identical results.</p></div>
<div class="card"><h3>Parallel-friendly</h3><p>Different accounts commit simultaneously in parallel spaces. Conflicts on one account are handled locally.</p></div>
<div class="card"><h3>Two arbitration modes</h3><p>Vote mode: the majority of spaces wins and a divergent space is corrected per transaction. Primary-space mode (in design, not yet shipping): one space decides, chosen from a preconfigured successor order, for conflict-heavy trades. Its cost is a liveness service (etcd by default), not throughput.</p></div>
<div class="card"><h3>Joining without stopping</h3><p>A new space joins block by block from a running space while the rest keep serving; the coordinator log is shipped to a hot standby.</p></div>
</div></div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">Performance</p><h2>Many remote hops collapse into one commit.</h2>
<ol class="flow">
<li><strong>Local calculation and validation.</strong> The atomic calculations, checks and requires of a scenario run in one process. The classic &ldquo;validation service, calculation service, posting service&rdquo; chain becomes a single commit.</li>
<li><strong>Parallel queries.</strong> Queries are declarative and never inside loops, so the compiler issues all reads of a scenario in parallel.</li>
<li><strong>One message, one commit.</strong> All conservation moves of a scenario are packed into one atomic command to QService: no two-phase commit and no cross-service locks.</li>
<li><strong>Rule push-down.</strong> Fees and similar rules can execute inside QService next to the data.</li>
</ol></div></section>

<section class="band" id="measured"><div class="wrap"><p class="kicker">Measured throughput</p><h2>QService, measured.</h2>
{metrics_table()}
<p class="table-note">Order-book matching generated from S++, with per-path tables, hand-written floors and raw data: <a class="link-arrow" href="/performance/">Performance and test data</a>.</p></div></section>

<section class="band"><div class="wrap"><p class="kicker">See it</p><h2>Run it on one desktop.</h2><p class="section-intro">The OPEX exchange demo runs a working exchange on QService on a single desktop machine.</p><div class="btn-row"><a class="btn btn-dark" href="/demos/#exchange">Exchange demo</a><a class="btn btn-outline" href="/product/">Back to product</a></div></div></section>
{cta_band()}'''
    return document('QService | S++ (ServPP)', 'QService is a business-agnostic conservation executor measured at over two million conserving transactions per second at large batch sizes, with no two-phase commit.', body, 'product')


def testing():
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Product / Testing and debugging</p><h1>Tests in business language. Traces in S++ names.</h1>
<p class="lead">Quality is built into the toolchain: unit and functional tests, difftest against the legacy system, generated tests and mutation analysis, and debugging that speaks the language of the business source.</p></div></section>

<section class="band"><div class="wrap"><p class="kicker">.spptest</p><h2>Tests business staff can read.</h2>
<div class="split"><div><p>A <code>.spptest</code> file states what a service must do in business terms. Conservation is checked in every test, and cross-domain fakes take one line.</p>
<ul><li><strong>White box:</strong> unit tests per atomic service with S++ line and branch coverage.</li><li><strong>Black box:</strong> functional tests, interface tests over real HTTP, and integration tests across deployments.</li></ul></div>
<div>{code(SNIPPET_TEST, 'SPP test: .spptest')}</div></div></div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">Difftest</p><h2>The old system is the answer key.</h2>
<p class="section-intro">Difftest runs the legacy program and the converted S++ on the same cases. Every difference is classified: intentional, converter defect, approved, or environment limit. Accepted difftests convert to <code>.spptest</code>, so a customer&rsquo;s tests no longer depend on the old system. See how it applies to a <a class="link-arrow" href="/cobol-to-java/">COBOL to Java conversion tool</a> and to <a class="link-arrow" href="/ai-legacy-migration/">AI-assisted legacy code migration</a>.</p></div></section>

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
<div class="card"><h3>Same tests everywhere</h3><p>The same tests run on every deployment (local in S++ Community; distributed and QService in S++ Enterprise) and must agree.</p></div>
</div></div></section>
{cta_band()}'''
    return document('Testing and debugging | S++ (ServPP)', 'S++ .spptest business-language tests, difftest against legacy systems, generated tests, mutation analysis, structured traces and JSR-45 debugging.', body, 'product')


def conversion():
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Conversion</p><h1>Convert legacy systems you can verify.</h1>
<p class="lead">Verifiable conversion of COBOL, C, RPG and Java to S++ is our main business: decades of core logic moved into a language people can review, with conservation checked by machines. The old system is the answer key. COBOL (with CICS, Db2 and JCL) is the proven path; RPG and C are assessed per codebase. Customer source never leaves the customer&rsquo;s machines.</p></div></section>

<section class="band"><div class="wrap"><p class="kicker">Method</p><h2>Interface first, then gate every step.</h2>
<ol class="flow">
<li><strong>Interface design.</strong> Participants, roles and interfaces are fixed before any logic is drafted.</li>
<li><strong>Per-section drafting.</strong> Each section of a program is drafted separately, by your own AI agent or the specialised S++ model, with the compiler as the first gate.</li>
<li><strong>Compile and difftest gate.</strong> Converted code must compile and agree with the original on the same cases.</li>
<li><strong>Classified acceptance.</strong> Every difference is classified as intentional, converter defect, approved, or environment limit, and acceptance is by signed result.</li>
</ol>
<p class="section-intro" style="margin-top:24px">The deliverable is S++ code plus a <code>.spptest</code> suite, maintainable without the old system. Read more: <a class="link-arrow" href="/cobol-to-java/">COBOL to Java conversion tool</a>, <a class="link-arrow" href="/ai-legacy-migration/">legacy code migration using AI</a>, <a class="link-arrow" href="/cics-db2-migration/">CICS to Java migration</a>.</p></div></section>

<section class="band band-white" id="toolkit"><div class="wrap"><p class="kicker">Toolkit</p><h2>The original runs as the answer key.</h2>
<p class="section-intro">Every conversion project includes our legacy-to-Java toolkit. It is not sold separately. It turns the original programs into executable Java, so the old behaviour can be replayed case by case beside the new S++, and it supplies the structure the S++ drafting starts from.</p>
<div class="grid grid-3">
<div class="card"><h3>COBOL: the proven path</h3><p>Batch and online programs with copybooks (including <code>COPY REPLACING</code>, <code>REDEFINES</code>, <code>OCCURS</code> and level-88 conditions), fixed and variable source formats, and <code>CALL</code> chains. Embedded SQL (cursors, <code>WHENEVER</code>, <code>SQLCODE</code>, commit) becomes Java data access. Common CICS commands (<code>SEND</code>, <code>RESP</code>/<code>RESP2</code>, TS/TD queues, <code>GETMAIN</code>, <code>INQUIRE</code>) and VSAM access are mapped to runtime calls. JCL job steps (<code>EXEC PGM</code>, <code>EXEC PROC</code>, <code>DD</code>, inline <code>SYSIN</code>, IDCAMS, SORT, IEBGENER) become runnable job classes.</p></div>
<div class="card"><h3>How it feeds S++</h3><ol class="flow"><li>The toolkit parses each program; its structure becomes a rule card and an S++ skeleton.</li><li>The converted original runs as the oracle on the same inputs as the S++.</li><li>The difftest gate compares outputs, records, COMMAREA bytes and abend codes; nothing is accepted on a difference that is not classified.</li></ol></div>
<div class="card"><h3>Evidence and limits</h3><p>IBM GENAPP: all 31 programs (CICS, Db2, VSAM) ran on the toolkit as the oracle; 746 operations, 0 differences. AWS CardDemo: the toolkit was tried first for each online program, with GnuCOBOL as the fallback; 3,558 cases, 0 differences. Converter defects found on the way are fixed and recorded, so the oracle follows COBOL semantics. Not covered yet: IMS DL/I (such programs are delivered as rule specifications), external PROCLIB expansion, and full JCL dataset semantics (GDG, DISP).</p></div>
</div>
<p class="table-note">RPG (with CL) and C conversion is available for projects at an earlier stage of maturity and is assessed per codebase. A C program can serve as its own oracle by running natively. No coverage figures are published for RPG or C.</p></div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">Evidence</p><h2>Results to date.</h2>
<div class="table-wrap" role="region" aria-label="Conversion evidence" tabindex="0"><table>
<thead><tr><th scope="col">Source system</th><th scope="col">Language</th><th scope="col">Result</th></tr></thead>
<tbody>
<tr><th scope="row">OPEX open-source exchange</th><td>Kotlin / JVM</td><td>Release 26.12: 93.0% of the business REST endpoints (373 of 401) verified directly against the original; 2,783 replay checkpoints in 82 runs, 0 unexplained differences. The 28 remaining endpoints proxy to services absent from the open-source tree.</td></tr>
<tr><th scope="row">AWS CardDemo (public sample, Apache-2.0)</th><td>COBOL (batch, CICS online, Db2)</td><td>44 programs converted; 3,558 difftest cases with 0 differences; 4,404 exported <code>.spptest</code> tests pass on S++.</td></tr>
<tr><th scope="row">IBM GENAPP insurance sample</th><td>COBOL (CICS, Db2)</td><td>All 31 programs converted; 746 compared operations (714 cases and four 8-step lifecycles) with 0 differences; 842 exported <code>.spptest</code> tests pass on S++. <a href="/demos/#genapp">Live demo</a>.</td></tr>
</tbody></table></div>
<p class="table-note">Per-program counts, the performance tables, methodology and downloadable data: <a class="link-arrow" href="/performance/">Performance and test data</a>.</p></div></section>

<section class="band" id="carddemo"><div class="wrap"><p class="kicker">Case study</p><h2>AWS CardDemo, converted from COBOL to S++.</h2>
<div class="split"><div><p>CardDemo is a public credit-card sample from AWS (Apache-2.0) with batch jobs, CICS online transactions and Db2 data. We converted every program that can be converted, then compared each against the COBOL original on about 2,700 difftest cases. There were 0 differences. All cases were then replayed as <code>.spptest</code> tests on S++, so the converted system can be maintained without the COBOL.</p>
<div class="btn-row">{demo_buttons('/demo/carddemo/', CARDDEMO_SOURCE, 'Try the live demo', primary=False)}</div></div>
<div><div class="notice"><p>The demo and its source are published in the public repository. The method is the same one we apply to private systems, which stay on the customer&rsquo;s own machines.</p></div></div></div></div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">Product</p><h2>SDK, Platform and your own AI agent.</h2>
<div class="grid grid-3">
<div class="card"><h3>SDK</h3><p>S++ Community: the open-source compiler, runtime and test tools, plus a local executor delivered as an MCP server that parses, difftests, checks and signs results.</p></div>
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
<div class="split"><div><p>The public AWS CardDemo credit-card sample (Apache-2.0): 44 programs converted (core batch jobs, CICS online flows with Db2 access, the IMS authorization flows and IMS batch utilities). 3,558 difftest cases against the COBOL original show 0 differences, and the exported native <code>.spptest</code> suites (4,404 tests) pass on S++.</p>
<p>Read the converted source alongside the original behaviour, and see what a concise, reviewable business layer looks like for a real card-management application.</p>
<div class="btn-row">{demo_buttons('/demo/carddemo/', CARDDEMO_SOURCE, 'Try CardDemo')}</div></div>
<div class="card"><h3>What you can check</h3><ul><li>Customer, account, card and transaction flows</li><li>Batch and online behaviour in one system</li><li>Business rules written once, in SPP</li><li>The difftest and <code>.spptest</code> evidence</li></ul><p style="margin-top:12px"><a class="link-arrow" href="/conversion/#carddemo">Case study</a></p></div></div></div></section>

<section class="band band-white" id="genapp"><div class="wrap"><p class="kicker">Demo 2 {demo_badge()}</p><h2>IBM GENAPP insurance sample converted from COBOL to S++: try it.</h2>
<div class="split"><div><p>The public IBM CICS General Insurance Application (GENAPP, EPL-2.0): customer and policy transactions over CICS, Db2 and VSAM. All 31 programs are converted. 714 independent cases and four 8-step lifecycles, 746 operations in all, were compared with the COBOL original and show 0 differences.</p>
<p>Add a customer, then add, inquire, update and delete motor, endowment, house and commercial policies. The Source tab shows the original COBOL beside the S++, and a summary counts COBOL lines against S++ business lines, with APP and PHY binding counted separately.</p>
<div class="btn-row">{demo_buttons('/demo/genapp/', GENAPP_SOURCE, 'Try GENAPP')}</div></div>
<div class="card"><h3>What you can check</h3><ul><li>Customer and four kinds of insurance policy</li><li>Add, inquire, update and delete in one system</li><li>COBOL and S++ side by side, program by program</li><li>The comparison results, in the repository</li></ul></div></div></div></section>

<section class="band" id="exchange"><div class="wrap"><p class="kicker">Demo 3 {demo_badge()}</p><h2>A super exchange on your personal desktop</h2>
<div class="split"><div><p>A working exchange, built on QService, runs on one desktop machine. It is based on the translation of the open-source OPEX exchange (Kotlin/JVM) into S++, release 26.12: 93.0% of the business REST endpoints (373 of 401) are verified directly against the original; the 28 remaining endpoints proxy to services absent from the open-source tree.</p>
<p>QService has been measured at over two million conserving transactions per second at large batch sizes, on a 2018 server CPU and on a 2019 GPU (see the <a class="link-arrow" href="/product/qservice/#measured">measured numbers</a> and their hardware line).</p>
<div class="btn-row">{demo_buttons('/demo/exchange/', EXCHANGE_SOURCE, 'Try the exchange')}</div></div>
<div class="card"><h3>Why it matters</h3><ul><li>Matching, wallets and settlement on one machine</li><li>Business rules readable in S++</li><li>Conservation checked on every trade</li><li>Same SPP can scale out on QService</li></ul></div></div></div></section>

<section class="band band-white" id="steady-state"><div class="wrap"><p class="kicker">Speed</p><h2>Steady-state cost of one business operation.</h2>
<p class="section-intro">What one operation costs once the program is warm, in the generated code, running as a local single process with an in-memory H2 database and one thread. No network, no replicas, no coordinator.</p>
<div class="table-wrap" role="region" aria-label="Steady-state cost per operation, local single-process generated code" tabindex="0"><table>
<thead><tr><th scope="col">Operation</th><th scope="col" class="num">Steady-state time</th></tr></thead>
<tbody>
<tr><th scope="row">Wallet transfer</th><td class="num">90 &micro;s</td></tr>
<tr><th scope="row">Exchange, one order (matching and settlement)</th><td class="num">2.68 ms</td></tr>
<tr><th scope="row">Bank deposit: <code>depositCash</code></th><td class="num">6.99 ms</td></tr>
</tbody></table></div>
<p class="table-note"><strong>Hardware:</strong> Intel Xeon E3-1275 v3 (Haswell, 3.5 GHz), one thread, H2 in memory. All code is generated (SPP+APP+compiler), run as a local single process. These are single-thread steady-state figures, not network latencies and not throughput claims; the large-batch QService figures elsewhere on this site are a different workload on different hardware, and the two sets of numbers are not comparable.</p></div></section>

<section class="band"><div class="wrap"><p class="kicker">More examples</p><h2>Petstore and deposit transactions.</h2>
<p class="section-intro">Both COBOL demos come from <a class="link-arrow" href="/cics-db2-migration/">CICS to Java migration</a> work; the method is described in <a class="link-arrow" href="/cobol-to-java/">COBOL to Java conversion</a>. The original examples remain available: an end-to-end commerce journey and bank-deposit transactions, with browsable source.</p>
<div class="btn-row"><a class="btn btn-dark" href="/examples/">Examples</a><a class="btn btn-outline" href="/sources/">Browse demo source</a></div></div></section>
{cta_band()}'''
    return document('Live demos | S++ (ServPP)', 'Try AWS CardDemo and IBM GENAPP converted from COBOL to S++, and an exchange that runs on a single desktop machine, built on QService.', body, 'demos')


def investors():
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Investors</p><h1>A programming language for business rules.</h1>
<p class="lead">AI is changing how software is written. S++ is designed to change how business software is understood, reviewed and maintained. Our ambition is to make executable business rules a durable foundation for software across industries.</p></div></section>

<section class="band"><div class="wrap prose"><p class="kicker">Investment thesis</p><h2>The next bottleneck is understanding software.</h2>
<p>Generating code is becoming easier. Knowing whether that code implements the right business policy remains difficult. A refund, an insurance eligibility decision, a manufacturing allocation and a financial settlement all require people to understand what the system will do, not simply whether it compiles.</p>
<p>S++ addresses this problem at the language level. Instead of treating business logic as a by-product of implementation, it makes participants, roles, atomic services, scenarios and consistency boundaries explicit. Business behavior can be expressed separately from choices about how it is deployed.</p>
<p><strong>Read them like documents. Test them like code. AI drafts, you approve.</strong> This is our design direction: AI assists with implementation, people remain accountable for business decisions, and compilers and tests check the properties they are designed to check.</p>

<h2>A language for business, not just finance</h2>
<p>The opportunity spans new applications and existing systems in commerce, manufacturing, insurance, logistics, financial services and other industries with complex business rules. Eligibility, pricing, approvals, calculations and descriptive updates matter just as much as the movement of money or inventory.</p>
<p>S++ organizes business behavior around four kinds of atomic service: query, check, calculate and update, with the quantum update as the dedicated form of update for conserved quantities. Larger scenarios compose these operations into business processes. Quantum transactions give conserved quantities such as balances, inventory and points a dedicated representation; conservation is a distinctive capability, not a restriction on the language's market.</p>

<h2>Why now</h2>
<ul><li><strong>AI-assisted development:</strong> as code generation accelerates, explicit business semantics and repeatable verification become more valuable. We aim to make S++ accessible to existing coding agents rather than require developers to adopt a separate AI ecosystem.</li><li><strong>Long-lived business systems:</strong> organizations need to preserve and change rules across generations of technology and staff. A readable executable representation offers a different approach to modernization.</li><li><strong>Programmable economic activity:</strong> real-time settlement, inventory allocation, usage-based billing and emerging agent-to-agent commerce create demand for explicit consistency and conservation guarantees within defined boundaries.</li></ul>

<h2>Three paths to adoption and commercialization</h2>
<ul><li><strong>Build new systems with S++ Community.</strong> Open-source tooling, examples and planned AI-agent guidance lower the barrier to experimentation. Our goal is sustained developer adoption and independently built applications.</li><li><strong>Scale with S++ Enterprise.</strong> Commercial capabilities include distributed deployment, transaction engines, QService and the high-performance central quantum store. Enterprise licensing is a path to revenue where these capabilities meet customer needs.</li><li><strong>Modernize existing systems.</strong> Conversion and differential testing offer a practical entry point for organizations with established business logic. Migration services are one commercial opportunity, not the definition of S++.</li></ul>
<p>These paths share one language and ecosystem. They describe our commercialization strategy, not a claim of existing customer revenue or contracted demand.</p>

<h2>Evidence today</h2>
<p>Published examples span subscription billing, lending, ledgers, manufacturing bills of materials and digital-asset exchange. The public demonstrations and book show how business rules are expressed and composed. Conversion evidence illustrates comparisons against existing implementations within the tested scope; matching test results do not establish complete behavioral equivalence.</p>
<p>QService demonstrates a specialized execution capability for conserved transactions. Published measurements exceed <a href="/#throughput">two million transactions per second</a> at large batch sizes on 2&times; AMD EPYC 7571 (Zen 1, 2018, 2.2 GHz), one configuration adding an NVIDIA V100S. See the <a href="/product/qservice/#measured">measurement table and hardware configuration</a> for the workload, batch-size dependence and context. This is not a throughput claim for arbitrary business applications.</p>
<p>We intend to evaluate AI-assisted S++ development with reproducible tasks and tests before making comparative productivity claims. The next milestones are independent developer use, repeatable onboarding, third-party applications and enterprise technical evaluations.</p>

<h2>What investment would accelerate</h2>
<ul><li><strong>Language and developer experience:</strong> compiler, SDK, documentation, testing tools and cross-industry examples.</li><li><strong>AI integration:</strong> reusable language guidance, agent tooling and reproducible evaluations that make business-rule generation and verification accessible.</li><li><strong>Enterprise engineering:</strong> distributed execution, QService, reliability, security and integration capabilities.</li><li><strong>Adoption and delivery:</strong> developer onboarding, design partnerships and evidence-led modernization projects.</li></ul>
<p>Our ambition is to establish S++ as a foundation for business software in the AI era. We welcome conversations with investors and partners who share that long-term view.</p>
<h2>Get in touch</h2>
<p>Write to <a class="link-arrow" href="mailto:{INVESTORS_EMAIL}">{INVESTORS_EMAIL}</a>. Tell us who you are and what you would like to explore.</p>
<div class="btn-row"><a class="btn btn-dark" href="mailto:{INVESTORS_EMAIL}?subject=S%2B%2B%20investment%20and%20partnership">Contact us</a><a class="btn btn-outline" href="/demos/">See it running</a><a class="btn btn-outline" href="/conversion/">Conversion evidence</a></div></div></section>'''
    return document('Investors | S++ (ServPP)', 'S++ is a programming language for business rules in the AI era. Explore the investment thesis, cross-industry opportunity, technical evidence and commercialization strategy.', body, 'investors')


def resources():
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Documentation</p><h1>Learn S++.</h1>
<p class="lead">Read the book, follow the tutorial, browse the SDK manuals and demo source, or start with the articles.</p></div></section>

<section class="band"><div class="wrap"><div class="grid grid-3">
<article class="card"><h3>The book</h3><p>The English edition on business modeling, language mechanisms and engineering practice. Publicly readable, all rights reserved.</p><p><a class="link-arrow" href="/book/">Read the book</a> &middot; <a class="link-arrow" href="/book/complete-manuscript/">Complete text</a></p></article>
<article class="card"><h3>Tutorial and SDK manuals</h3><p>A first scenario, persistence and custom services, technical services and the SDK user guide.</p><p><a class="link-arrow" href="/tutorial/">Tutorial</a> &middot; <a class="link-arrow" href="/sdk/user-guide/">SDK user guide</a> &middot; <a class="link-arrow" href="/sdk/technical-services/">Technical services</a></p></article>
<article class="card"><h3>Language guide and reference</h3><p>How SPP, APP and PHY separate business from realization, with working excerpts, and the references for the text, set and filter operators.</p><p><a class="link-arrow" href="/guide/">Guide</a> &middot; <a class="link-arrow" href="/reference/string-operators/">String operators</a> &middot; <a class="link-arrow" href="/reference/set-operators/">Set and filter operators</a></p></article>
<article class="card"><h3>Articles and release notes</h3><p>Practical introductions and release notes for S++ Community and S++ Enterprise.</p><p><a class="link-arrow" href="/articles/">All articles</a> &middot; <a class="link-arrow" href="/releases/26.12/">S++ 26.12 &ldquo;Altair&rdquo;</a></p></article>
<article class="card"><h3>Examples and source</h3><p>Petstore and bank-deposit examples, with online source browsing and ZIP downloads.</p><p><a class="link-arrow" href="/examples/">Examples</a> &middot; <a class="link-arrow" href="/sources/">Source browser</a></p></article>
<article class="card"><h3>Code</h3><p>S++ Community (the open-source edition) and the public examples repository. <a href="/editions/">Editions</a>.</p><p><a class="link-arrow" href="{GITHUB_BASIC}">spp-basic</a> &middot; <a class="link-arrow" href="{GITHUB_EXAMPLES}">spp-examples</a></p></article>
</div></div></section>
{cta_band('Questions?', 'Write to us and we will point you to the right material.')}'''
    return document('Documentation | S++ (ServPP)', 'Documentation for S++ (ServPP): the book, tutorial, SDK manuals, articles, examples and source.', body, 'resources')


PERF_HARDWARE = "2&times; AMD EPYC 7571 (Zen 1, 2018, 2.2 GHz max), 128 threads, 128 GB RAM, JDK 25, Linux 6.8; numbers from fully generated code (SPP+APP+compiler), no hand-written server code."


def perf_table(caption, head, rows, label):
    cells = ''.join('<th scope="col"' + (' class="num"' if i else '') + '>' + h + '</th>' for i, h in enumerate(head))
    body = ''.join('<tr><th scope="row">' + r[0] + '</th>' + ''.join(f'<td class="num">{c}</td>' for c in r[1:]) + '</tr>' for r in rows)
    return (f'<div class="table-wrap" role="region" aria-label="{label}" tabindex="0"><table><thead><tr>{cells}</tr></thead>'
            f'<tbody>{body}</tbody></table></div><p class="table-note">{caption}</p>')


E3_HARDWARE = 'Intel Xeon E3-1275 v3 (Haswell, 3.5 GHz)'

# Placeholders {{E3_MEASURED}} and {{LADDER_TABLE}} are filled by the release lead (numbers from the e3 bench).
LADDER_SECTION = '''<section class="band band-white" id="cpu-ladder"><div class="wrap"><p class="kicker">Estimate, not measured</p><h2>What other CPUs would do: a single-thread ladder.</h2>
<p class="section-intro">Only the first row was measured. The other rows scale that measurement by each CPU&rsquo;s published single-thread benchmark score relative to the e3 machine. They are labelled estimates.</p>
<div class="table-wrap" role="region" aria-label="Estimated matcher performance on other CPUs, extrapolated from the e3 measurement" tabindex="0"><table>
<thead><tr><th scope="col">CPU</th><th scope="col" class="num">Single-thread ratio vs e3</th><th scope="col" class="num">Estimate (conservative&ndash;optimistic)</th></tr></thead>
<tbody>
<tr><th scope="row">Intel Xeon E3-1275 v3 (Haswell, 3.5 GHz): <strong>measured</strong></th><td class="num">1.00</td><td class="num">{{E3_MEASURED}}</td></tr>
{{LADDER_TABLE}}
</tbody></table></div>
<p class="table-note"><strong>Method:</strong> estimate = measured e3 result &times; (single-thread score of the CPU &divide; single-thread score of the e3), with a conservative and an optimistic ratio. <strong>This is an estimate, not a measurement, and is uncertain by about &plusmn;30%.</strong> Memory, cache and core count are not modelled. Measured row: <strong>Hardware:</strong> Intel Xeon E3-1275 v3 (Haswell, 3.5 GHz), all code generated (SPP+APP+compiler). Scores: <a href="https://www.cpubenchmark.net/singleThread.html">PassMark single-thread ratings</a> and the <a href="https://www.cpubenchmark.net/">PassMark CPU Benchmarks</a> pages of each listed CPU.</p>
</div></section>
'''


def performance():
    paths = perf_table(
        'Median of six independent JVM runs; the range over the six runs is in brackets. Hosted paths run in one process, without a network. '
        'The coordinator row adds signed publish, request encoding, envelope, dispatch, decoding, execution, reply and the vote of one replica, still without a network.',
        ['Path', 'Throughput', 'Average &micro;s / command', 'p50 / p99 &micro;s', 'Bytes allocated / command'],
        [
            ('Generated services, one space, one thread (raw)', '445,107 commands/s<br>(439,548&ndash;469,921)', '2.247<br>(2.128&ndash;2.275)', '1.71 / 7.28', '1,094'),
            ('Hosted direct, 1 caller, one market', '198,794 orders entered/s<br>(119,720&ndash;209,169)<br>144,149 fills/s<br>(86,811&ndash;151,672)', '4.91 (from 203,723 offered commands/s)', '3.27 / 11.36', '1,467'),
            ('Hosted push through the coordinator layer, 1 caller, 1 replica', '56,626 commands/s<br>(36,845&ndash;58,761)', '17.66<br>(17.02&ndash;27.14)', '11.96 / 57.9', '2,897'),
        ], 'Throughput and latency by execution path')
    stages = perf_table(
        'Coordinator layer, 1 caller: average microseconds per command in each stage, median of six runs. Stage medians are taken separately and need not add up to the 17.66 total. '
        'A hand-written program doing the same coordinator work takes 5.6&ndash;5.9 &micro;s per command in total.',
        ['Stage', 'Average &micro;s / command'],
        [('Request encoding', '1.79'), ('Envelope write and read', '2.54'), ('Dispatch', '1.48'), ('Decoding', '0.97'), ('Binding', '0.57'),
         ('Business execution (generated matching)', '3.23'), ('Result construction', '1.49'), ('Finish', '0.44'), ('Retire to vote', '1.81'), ('Vote and return', '1.52'), ('Caller reads fills', '0.44')],
        'Coordinator-layer stages')
    diff = perf_table(
        'Differential tests compare the S++ conversion with the original system on the same inputs. '
        'Counts come from the evidence files published below; each file lists every program or suite.',
        ['System', 'Original language', 'Compared', 'Differences', 'Exported .spptest tests'],
        [
            ('AWS CardDemo (public sample)', 'COBOL: batch, CICS online, Db2', '3,558 cases, 44 programs', '0', '4,404 pass, 0 fail, 0 skipped'),
            ('IBM CICS GENAPP (public sample)', 'COBOL: CICS, Db2', '746 operations: 714 cases plus four 8-step lifecycles; 31 programs converted', '0', '842 pass, 0 fail, 0 skipped'),
            ('OPEX exchange (open source)', 'Kotlin / JVM, PostgreSQL', '2,783 checkpoints in 82 runs (release 26.12)', '0 unexplained; 55 classified departures (2,728 exact)', 'not exported'),
        ], 'Differential test results')
    parity = perf_table(
        'Tests passing, with 0 differences against the native run. &ldquo;Native&rdquo; is the S++ Community runtime. The Petstore counts differ per runtime because each runtime&rsquo;s suite has its own test set; they are not meant to be equal. The Native column was measured on the full CardDemo suite (146 files, 4,404 tests), all of which is in the public demo in this repo, all passing (tools/run-spptest.sh, Basic 26.12). The Spring Boot and TypeScript columns were last measured on the earlier 3,823-test suite (126 files) and have not been re-run. GENAPP&rsquo;s generated project uses no database tables, so the PostgreSQL run verifies datasource wiring, not DB-backed logic.',
        ['Demo', 'Native', 'Spring Boot, H2', 'Spring Boot, PostgreSQL', 'TypeScript'],
        [
            ('AWS CardDemo', '4,404', '3,823', '3,823', '3,823'),
            ('IBM GENAPP', '842', '842', '842', '842'),
            ('Bank deposit', '90', '90', '90', '90'),
            ('Petstore', '42 (+1 skipped)', '68', '68', '28'),
            ('Credit card platform', '269', '269', '269', '269'),
        ], 'Test parity across runtimes')

    oss = perf_table(
        'One slice of each project, replayed against the unmodified upstream code at the pinned commit. Out-of-scope parts are listed in <code>oss-slices.csv</code>. Totals over the eleven slices: 153,113 cases, 1,959,885 compared fields, 0 differing cases.',
        ['Slice (upstream, licence)', 'What was converted', 'Cases', 'Fields compared', 'Differences'],
        [
            ('<a class="link-arrow" href="https://github.com/apache/fineract">Apache Fineract</a> (Apache-2.0)', 'Loan repayment schedule generation', '2,880', '167,040', '0'),
            ('<a class="link-arrow" href="https://github.com/killbill/killbill">Kill Bill</a> (Apache-2.0)', 'Recurring and fixed invoice item generation, proration, bill cycle day', '7,697', '229,330', '0'),
            ('<a class="link-arrow" href="https://github.com/formancehq/ledger">Formance Ledger</a> and <a class="link-arrow" href="https://github.com/formancehq/numscript">Numscript</a> (MIT)', 'Numscript posting semantics: sources, destinations, allotments, overdraft', '7,620', '90,156', '0'),
            ('<a class="link-arrow" href="https://github.com/dotnet/eShop">eShop Ordering.Domain</a> (MIT)', 'Order, order item and buyer aggregate logic; 14,523 command sequences replayed step by step', '69,669', '703,447', '0'),
            ('<a class="link-arrow" href="https://github.com/apache/ofbiz-framework">Apache OFBiz</a> manufacturing (Apache-2.0)', 'Bill of materials explosion with virtual products and rules', '9,400', '335,332', '0 (9,235 exact, 165 classified departures)'),
            ('<a class="link-arrow" href="https://github.com/solidusio/solidus">Solidus</a> (BSD-3-Clause)', 'Promotion calculators, default tax, promotion eligibility rules', '9,000', '9,000', '0'),
            ('<a class="link-arrow" href="https://github.com/juspay/hyperswitch">Hyperswitch</a> (Apache-2.0)', 'Amount conversion, surcharges, payment and payout status rules', '29,041', '85,207', '0 (28,417 exact, 624 classified departures)'),
            ('<a class="link-arrow" href="https://github.com/cboxdk/laravel-tax">Cbox Tax</a> (MIT)', 'EU VAT place of supply, rate bands, invoice rounding', '3,840', '61,698', '0'),
            ('<a class="link-arrow" href="https://github.com/Kamra-PMS/kamra-pms">Kamra PMS</a> (Apache-2.0)', 'Hotel inventory, pricing, cancellation fees, folio', '4,846', '62,488', '0 (8 classified departures)'),
            ('<a class="link-arrow" href="https://github.com/jvillatox/loyaltyos">LoyaltyOS</a> (MIT)', 'Points earn, redeem, expire and reverse over lots', '4,800', '153,384', '0'),
            ('<a class="link-arrow" href="https://github.com/dkunall/claimpilot">ClaimPilot</a> (MIT)', 'Insurance rating, endorsement planning, claim triage and payout', '4,320', '62,803', '0'),
        ], 'Open-source slice results')

    def dl(name, text):
        return f'<li><a href="/data/{name}"><code>{name}</code></a> &ndash; {text}</li>'
    downloads = ''.join([
        dl('README.md', 'what each file is, how the summaries are chosen, reproduce commands'),
        dl('performance/performance-summary.json', 'medians, ranges, selection rules, workload checksum'),
        dl('performance/opex-generated-raw-passes.csv', 'every pass of the raw runs'),
        dl('performance/opex-hosted-direct-runs.csv', 'every run, 1 caller'),
        dl('performance/opex-coordinator-passes.csv', 'every pass of the coordinator-layer runs, with stages'),
        dl('performance/opex-hand-written-coordinator-floor.csv', 'the hand-written lower bound'),
        dl('performance/extract-perf-csv.py', 'rebuilds the CSV files from the raw benchmark logs'),
        dl('verification/carddemo-programs.csv', 'CardDemo cases and tests per program'),
        dl('verification/genapp-programs.csv', 'GENAPP operations per program and lifecycle'),
        dl('verification/opex-checkpoints.csv', 'OPEX checkpoints per suite'),
        dl('verification/opex-coverage-summary.json', 'the OPEX coverage figure and checkpoint totals'),
        dl('verification/oss-slices.csv', 'open-source slices: upstream, licence, pinned commit, scope, counts'),
        dl('verification/oss/fineract-difftest-summary.txt', 'runner output for each slice (eleven files, same folder)'),
        dl('NOTICE-third-party.md', 'upstream projects, licences, pinned commits'),
    ])
    body = f"""
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Evidence</p><h1>Performance and test data.</h1>
<p class="lead">What we measured, what we compared against the original systems, how, and what is not covered. Raw files are published for download.</p></div></section>

<section class="band"><div class="wrap">
<div class="notice"><p><strong>Hardware for every performance number on this page:</strong> {PERF_HARDWARE} The server was shared with other jobs, so results carry noise; we list ranges and every individual run. Data as of 2026-12-07.</p></div>
<ul class="toc-list" style="margin-top:24px"><li><a href="#performance">Performance</a></li><li><a href="#matcher-keys">Matcher and APP performance keys</a></li><li><a href="#cpu-ladder">CPU ladder (estimate)</a></li><li><a href="#limits">Known limits</a></li><li><a href="#pending">In progress</a></li><li><a href="#correctness">Correctness data</a></li><li><a href="#method">Methodology</a></li><li><a href="#downloads">Downloads</a></li></ul>
</div></section>

<section class="band band-white" id="performance"><div class="wrap"><p class="kicker">Performance</p><h2>An exchange order book, generated from S++.</h2>
<p class="section-intro">The workload is the matching core of the OPEX exchange translation: 23,266 commands from 150 seeds (19,427 limit orders and 3,839 cancellations) on one market, in memory. The business code is read-only S++ (not edited for speed), the APP file selects representations, and the compiler generates the services that QService hosts. There is no OPEX-specific optimisation in the runtime.</p>
{paths}
<h3 style="margin-top:36px">Where the coordinator layer spends its time</h3>
{stages}
<h3 style="margin-top:36px">Against hand-written floors</h3>
<p>We also measure how fast a hand-written program could do the same work, to know how far the generated code is from the floor. These programs are baselines, not product code.</p>
<ul>
<li><strong>Matching, one thread:</strong> a hand-written prototype of the same order book took 0.571 &micro;s per command. The generated path takes 2.247 &micro;s, so the prototype is about 3.9 times faster. The prototype figure is a single recorded measurement from our research notes and is not in the data files.</li>
<li><strong>Coordinator layer:</strong> the hand-written floor takes 5.6&ndash;5.9 &micro;s per command (171,000&ndash;180,000 commands/s, 2,221 bytes per command, <a href="/data/performance/opex-hand-written-coordinator-floor.csv">four passes</a>). The generated and generic framework path takes 17.66 &micro;s, about 3 times the floor. Business execution itself is 3.2 &micro;s of that; the rest is general multi-replica ordering, voting and recovery machinery that the floor leaves out.</li>
</ul>
<p class="table-note">QService and the coordinator layer are S++ Enterprise components; the generated business code is the same in both editions. Measured on the main branches of spp-basic and QService on 2026-12-06 and 2026-12-07, pinned to 8 hardware threads (4 for the coordinator-layer runs), median of six runs; the coordinator-layer numbers were taken after a round of optimisation of the framework path on 2026-12-07.</p>
</div></section>

<section class="band" id="matcher-keys"><div class="wrap"><p class="kicker">December 2026</p><h2>Faster matching, selected explicitly in APP.</h2>
<p class="section-intro">The generated order-book matcher on the OPEX exchange model, final 26.12 build. Every optimisation is an explicit, documented APP key: a static price-level book, 64-bit decimal storage, columnar quantum rows, per-caller entry lanes and report tuples. The compiler applies nothing that the APP file does not select, and with a key left out the generated code is byte-identical to the code without it. The business S++ was not edited. Each key, with its effect, preconditions and semantic guarantee, is listed in the <a class="link-arrow" href="https://github.com/lidonge/spp-basic/blob/main/docs/reference/app-performance-keys.md">APP performance keys reference</a>.</p>
<div class="table-wrap" role="region" aria-label="Matcher performance, December 2026" tabindex="0"><table>
<thead><tr><th scope="col">Measurement</th><th scope="col" class="num">Result</th></tr></thead>
<tbody>
<tr><th scope="row">Matcher alone, time per order</th><td class="num">2,079 ns/order<br>(1M orders)</td></tr>
<tr><th scope="row">Multi-market: 16 markets &times; 4 callers, matched orders per second</th><td class="num">3.00 million/s</td></tr>
</tbody></table></div>
<p class="table-note"><strong>Hardware:</strong> 2&times; AMD EPYC 7571 (Zen 1, 2.2 GHz). All code is generated (S++ + APP + compiler); there is no hand-written server code. &ldquo;Matcher alone&rdquo; drives the generated matching rounds directly, without the entry path or the coordinator layer, so it is not comparable with the table above. The multi-market run was taken on a shared server at load 33&ndash;45. Measured 2026-12-10 on the main branches of spp-basic and QService (an S++ Enterprise component).</p>
</div></section>

{LADDER_SECTION}

<section class="band" id="limits"><div class="wrap"><p class="kicker">Known limits</p><h2>What these numbers do not show.</h2>
<ul>
<li><strong>No network, no replicas beyond one.</strong> The raw path excludes the coordinator, voting, signing and network. The hosted rows are in-process calls. The coordinator row has one replica and no network or replication.</li>
<li><strong>Noise.</strong> A shared server: one run of the 1-caller test dropped to 119,720 orders/s.</li>
<li><strong>Latency is per command inside the process.</strong> It is not an end-to-end client latency over a network.</li>
<li><strong>One workload.</strong> All figures use the same single-market order trace. Other businesses will differ.</li>
</ul></div></section>

<section class="band" id="compiled-scenarios"><div class="wrap"><p class="kicker">Scenarios end to end</p><h2>Converted CardDemo and GENAPP scenarios, before and after the generator work.</h2>
<p class="section-intro">Whole scenarios generated from S++ (business source unchanged), measured against a hand-written plain-Java floor doing the same reads and writes in one transaction. Every run first replays a captured difftest case and must match the legacy answer; the difftests gave the same results before and after (for example billpay 80/0, posting 76/0, account update 142/0).</p>
<div class="table-wrap" role="region" aria-label="Compiled scenario results" tabindex="0"><table>
<thead><tr><th scope="col">Workload</th><th scope="col">Database</th><th scope="col" class="num">p50 @1 floor</th><th scope="col" class="num">p50 @1 before</th><th scope="col" class="num">p50 @1 after</th><th scope="col" class="num">ops/s @16 floor</th><th scope="col" class="num">ops/s @16 before</th><th scope="col" class="num">ops/s @16 after</th><th scope="col" class="num">after ÷ before</th><th scope="col" class="num">floor ÷ after</th></tr></thead>
<tbody>
<tr><th scope="row">billpay (CardDemo bill payment)</th><td>H2</td><td class="num">52 µs</td><td class="num">536 µs</td><td class="num">255 µs</td><td class="num">25,532</td><td class="num">11,633</td><td class="num">26,834</td><td class="num">×2.3</td><td class="num">1.0×</td></tr>
<tr><th scope="row">billpay</th><td>PG16 sync on</td><td class="num">4.7 ms</td><td class="num">92.2 ms</td><td class="num">7.3 ms</td><td class="num">1,505</td><td class="num">198</td><td class="num">1,619</td><td class="num">×8.2</td><td class="num">0.9×</td></tr>
<tr><th scope="row">billpay</th><td>PG16 sync off</td><td class="num">1.6 ms</td><td class="num">77.5 ms</td><td class="num">3.3 ms</td><td class="num">8,202</td><td class="num">198</td><td class="num">4,264</td><td class="num">×21.5</td><td class="num">1.9×</td></tr>
<tr><th scope="row">posting (CardDemo transaction posting)</th><td>H2</td><td class="num">133 µs</td><td class="num">1.3 ms</td><td class="num">578 µs</td><td class="num">6,403</td><td class="num">4,110</td><td class="num">7,479</td><td class="num">×1.8</td><td class="num">0.9×</td></tr>
<tr><th scope="row">posting</th><td>PG16 sync on</td><td class="num">7.8 ms</td><td class="num">73.1 ms</td><td class="num">13.7 ms</td><td class="num">1,439</td><td class="num">212</td><td class="num">948</td><td class="num">×4.5</td><td class="num">1.5×</td></tr>
<tr><th scope="row">posting</th><td>PG16 sync off</td><td class="num">3.9 ms</td><td class="num">63.2 ms</td><td class="num">10.0 ms</td><td class="num">3,348</td><td class="num">210</td><td class="num">1,417</td><td class="num">×6.7</td><td class="num">2.4×</td></tr>
<tr><th scope="row">acctupd (CardDemo account update)</th><td>H2</td><td class="num">41 µs</td><td class="num">2.5 ms</td><td class="num">1.1 ms</td><td class="num">62,416</td><td class="num">2,235</td><td class="num">8,087</td><td class="num">×3.6</td><td class="num">7.7×</td></tr>
<tr><th scope="row">acctupd</th><td>PG16 sync on</td><td class="num">5.0 ms</td><td class="num">108.1 ms</td><td class="num">12.9 ms</td><td class="num">2,244</td><td class="num">158</td><td class="num">1,075</td><td class="num">×6.8</td><td class="num">2.1×</td></tr>
<tr><th scope="row">acctupd</th><td>PG16 sync off</td><td class="num">1.6 ms</td><td class="num">80.7 ms</td><td class="num">8.0 ms</td><td class="num">7,890</td><td class="num">194</td><td class="num">1,918</td><td class="num">×9.9</td><td class="num">4.1×</td></tr>
<tr><th scope="row">txnadd (CardDemo add transaction, no DB I/O)</th><td>H2</td><td class="num">mem</td><td class="num">198 µs</td><td class="num">46 µs</td><td class="num">mem</td><td class="num">22,354</td><td class="num">65,514</td><td class="num">×2.9</td><td class="num">—</td></tr>
<tr><th scope="row">gaadd (GENAPP add policy, in-memory storage)</th><td>H2</td><td class="num">mem</td><td class="num">158 µs</td><td class="num">17 µs</td><td class="num">mem</td><td class="num">18,453</td><td class="num">187,087</td><td class="num">×10.1</td><td class="num">—</td></tr>
<tr><th scope="row">gainq (GENAPP inquire policy, in-memory storage)</th><td>H2</td><td class="num">mem</td><td class="num">82 µs</td><td class="num">7.6 µs</td><td class="num">mem</td><td class="num">37,598</td><td class="num">383,406</td><td class="num">×10.2</td><td class="num">—</td></tr>
</tbody></table></div>
<p class="table-note"><strong>Hardware:</strong> 2&times; AMD EPYC 7571 (Zen 1, 2018, 2.2 GHz), 128 threads, 128 GB RAM, JDK 25, Linux 6.8; benchmark JVM pinned to 8 hardware threads of one NUMA node, PostgreSQL 16.14 on another, both reserved for the window. Fully generated S++ (SPP+APP+compiler), no hand-written server code. H2 2.2.224 in memory; PostgreSQL in Docker over loopback with <code>fsync=on</code>, run once with <code>synchronous_commit=on</code> and once <code>off</code>; the commit wait is a database durability setting, not an S++ requirement. p50 at 1 caller, throughput at 16 closed-loop callers, measured 2026-12-06. &ldquo;floor &divide; after&rdquo; is how many times the hand-written floor out-runs the generated code (1.0&times; is parity); &ldquo;mem&rdquo; means the floor is in-memory logic only. Before: the runtime opened a new database connection per transaction; after: pooled connections, no write for readonly scenarios, cached reflection plans and an update-then-insert row rewrite, all in the generator and runtime. On H2 the account update still runs 7.7&times; below its floor; the remaining cost is runtime CPU and is being worked on.</p></div></section>

<section class="band band-white" id="deployment-modes"><div class="wrap"><p class="kicker">Deployment modes</p><h2>The same S++, six topologies, faults injected.</h2>
<p class="section-intro">The Petstore example (three applications, money and stock through a central ledger) ran unchanged in one process (S++ Community) and in five multi-process topologies (S++ Enterprise): Docker Compose with the native coordinator and with DTM, Kubernetes (kind with generated Helm charts, faults from Chaos Mesh) with both coordinators, and across two hosts. Each run drove 40 customer journeys with deterministic request keys while killing, pausing, partitioning or slowing applications, databases and the coordinator; the client resent with the same key on <code>503</code>. Afterwards the stores were read directly: money and stock sums are zero, no position is negative, and every customer wallet is exact. Across 56 runs (2,135 journeys) there was no wallet mismatch, and every topology matched the single-process result. Not yet covered: QService topologies and a Petstore TCC topology; a process killed between stages with the native coordinator relies on in-process compensation, so DTM is recommended for multi-process production.</p>
<p class="table-note"><strong>Hardware:</strong> one host, 2&times; AMD EPYC 7571 (Zen 1, 2018, 2.2 GHz), 128 GB RAM, containers pinned to 32 hardware threads; the cross-host runs add an Intel Xeon E3-1275 v3 (4 cores) on the same LAN. These are correctness runs, not throughput measurements.</p></div></section>
<section class="band band-white" id="pending"><div class="wrap"><p class="kicker">In progress</p><h2>Measurements still running.</h2>
<div class="grid grid-2">
<div class="card"><h3>Central quantum store <span class="badge">In progress</span></h3><p>Throughput and latency of scenarios on the shared quantum store of a centralized deployment (the high-performance store is an S++ Enterprise component). <strong>Measurement in progress.</strong> No figures are published yet.</p></div>
</div>
<p class="table-note">Sections will be added here, with their raw files, when the runs are complete. For earlier batch-size measurements of QService on a CPU and an entry-level GPU, see <a href="/product/qservice/">QService</a>.</p>
</div></section>

<section class="band" id="correctness"><div class="wrap"><p class="kicker">Correctness data</p><h2>The original system is the answer key.</h2>
{diff}
<h3 style="margin-top:36px">Test parity across runtimes</h3>
{parity}
<h3 style="margin-top:36px">OPEX exchange: checkpoints and coverage</h3>
<p>Release 26.12 (tag <code>opex2spp-26.12</code>, 2026-12-09) re-ran every suite on one tree: 82 runs give 2,783 checkpoints, replayed against the pinned original (<a class="link-arrow" href="https://github.com/opexdev/core">opexdev/core</a>, MIT) over a PostgreSQL 16 oracle. 2,728 are exact, 55 are classified departures, and none differs unexplained. The per-suite counts of this release are in <a href="/data/verification/opex-checkpoints.csv"><code>opex-checkpoints.csv</code></a>. Measured on 2&times; AMD EPYC 7571 (Zen 1, 2.2 GHz). The 55 classified departures, by suite: core trading 3 (a rejected-row record differs for fill-or-kill, market GTC and unsupported constraints); wallet consumers 2 (the oracle harness has no transaction proxy); wallet admin leftovers 6 (the original fails with a database error when two or more deposit statuses are given); fee configuration 1 (missing-row insert in the original); accountant activity 3 (the original cache ignores the reporting currency); blockchain gateway admin 10 (defects of the source); pair settings 4 (order types rendered in canonical form, and a duplicate-insert crash); live order reads 4; market REST 1 (null-pointer crash in the original when no status is given); profile pf2 4 and profile pf2 API 3 (page-request crashes in the original, answered as validation errors); price management API 2 (the S++ margin is declared with 10 digits, 6 of them fractional, and keeps six); market pair list 2 (the original keeps 18 fraction digits; the accepted S++ type keeps 12); wallet snapshot statistics 5 (two snapshot rows on the same day); on-chain localization API 4 (2 setup rows that the original cannot insert, and 2 surrogate-id gaps after a conflicting re-save; row content is identical); gateway API 1 (the original rejects the update body before the controller runs). The full-stack Docker Compose comparison was not part of this run and remains open. The 2026-12-07 run, before this release, had 1,930 checkpoints in 45 suites (1,885 exact, 45 classified).</p>
<div class="grid grid-3" style="margin-top:20px">
<div class="card"><div class="stat">93.0%</div><p class="stat-label">of the business REST endpoints are verified directly against the original: 373 of 401 (release 26.12); counting REST endpoints, Kafka handlers and jobs together, 396 of 424 (93.4%)</p></div>
<div class="card"><div class="stat">476</div><p class="stat-label">REST endpoints in the original; 75 judged technical and replaced by open-source components, leaving a denominator of 401</p></div>
<div class="card"><div class="stat">2,783</div><p class="stat-label">replay checkpoints in 82 runs: 2,728 exact, 55 classified, 0 differ</p></div>
</div>
<p class="table-note">An endpoint counts as verified only when its business logic was replayed against the original at that endpoint. The mapping from endpoint to checkpoint set is a judgement, not a machine proof, and the translation is not complete: 28 REST endpoints are not translated (configuration, content and user-level endpoints, support endpoints and the landing external-rate endpoint). Their handlers proxy to opex-config, opex-support and opex-storage, which are absent from the pinned open-source tree, and the route <code>/v1/rate/{{base}}/EXTERNAL</code> has no backend there either. This is the only OPEX coverage figure we publish, with the all-handlers figure of the same release.</p>
<h3 style="margin-top:36px">Open-source slices</h3>
{oss}
</div></section>

<section class="band band-white" id="method"><div class="wrap"><p class="kicker">Methodology</p><h2>How the oracles work.</h2>
<div class="grid grid-2">
<div class="card"><h3>COBOL: run the original</h3><p>CardDemo batch and online programs run under GnuCOBOL; Db2 programs run through an embedded-SQL layer over PostgreSQL. GENAPP's COBOL is converted to Java by our conversion toolkit and run, with H2 for storage. For each case we compare process status, abends, output file or screen bytes, database rows and checksums with the S++ side.</p></div>
<div class="card"><h3>Open source: run the upstream code</h3><p>For Java, .NET, Ruby, Go and Kotlin projects the oracle is the upstream source, compiled unmodified at the pinned commit, driven with seeded input grids that include boundaries, rejections and unusual orders. Persistence and servers are replaced by fixtures where a slice excludes them.</p></div>
<div class="card"><h3>What &ldquo;exact&rdquo; and &ldquo;classified&rdquo; mean</h3><p><strong>Exact:</strong> both sides agree, including defects of the original that the conversion reproduces on purpose. <strong>Classified departure:</strong> the S++ output differs on purpose, with a named reason, usually a crash or information loss in the original. A classified difference is never counted as a pass without being listed. <strong>Differ:</strong> an unexplained difference; every published table has none.</p></div>
<div class="card"><h3>Then the tests are native</h3><p>Accepted comparisons are exported as <code>.spptest</code> suites that run on S++ alone, so the converted system is maintained without the original. The counts above are tests run by the stock S++ test command with no failures and no skips.</p></div>
</div>
<h3 style="margin-top:28px">What is not covered</h3>
<ul>
<li>The tests prove agreement on the cases we generated, not on all possible inputs. Seeded grids are broad but finite.</li>
<li>A slice is a slice. Each open-source row lists what was left out (persistence, servers, plugins and more) in <code>oss-slices.csv</code>.</li>
<li>CardDemo's IMS programs run against an IMS call shim in the oracle, not a real IMS runtime. A small number of CardDemo cases (91) have no complete native test; the per-program file lists them.</li>
<li>The OPEX translation covers 373 of 401 business REST endpoints (see coverage above) and its full-stack Compose comparison is still open.</li>
<li>Performance numbers are in-process, single-server and on one workload; see the limits above.</li>
</ul>
<p class="table-note">The converted S++ and oracle drivers for the open-source slices and the OPEX translation workspace are not yet public. CardDemo, GENAPP and the OPEX exchange demo are in the <a href="{GITHUB_EXAMPLES}">public examples repository</a>, with per-case reports and commands to re-run them.</p>
</div></section>

<section class="band" id="downloads"><div class="wrap"><p class="kicker">Downloads</p><h2>Raw data and summaries.</h2>
<p class="section-intro">MIT-licensed, except where <code>NOTICE-third-party.md</code> says otherwise. We do not publish the order trace used as the workload (only its SHA-256, in the summary file), customer material, or the source of the S++ Enterprise modules (QService and distributed deployment).</p>
<ul class="toc-list" style="display:block">{downloads}</ul>
<p class="table-note">CardDemo, GENAPP and OPEX per-case evidence files are in the examples repository: <a href="{CARDDEMO_SOURCE}">CardDemo</a>, <a href="{GENAPP_SOURCE}">GENAPP</a>, <a href="{EXCHANGE_SOURCE}">OPEX exchange demo</a>.</p>
</div></section>
{cta_band('Want to see a measurement run?', 'Evaluators can ask us to run or witness any of these tests on their own workload.')}"""
    return document('Performance and test data | S++ (ServPP)', 'Measured performance of S++ generated services, differential test counts against the original COBOL, Java, Kotlin and other systems, methodology, and downloadable raw data.', body, 'performance')



# ---------------------------------------------------------------- editions, releases, reference

def editions_table():
    rows = [
        ('Compiler and generator (SPP, APP, PHY)', 'Yes: the full compiler, fully optimised', 'Yes: the same compiler'),
        ('Single-process (<code>LOCAL</code>) runtime: one or more domains in one JVM', 'Yes', 'Yes'),
        ('Standard quantum store in the same process (<code>jdbcQuantum</code>), in-process saga compensation', 'Yes', 'Yes'),
        ('CLI, editor tooling, <code>.spptest</code> tests, difftest, traces', 'Yes', 'Yes'),
        ('Public extension interfaces (SPIs) for deployment, transaction engines and stores', 'Yes', 'Yes'),
        ('Multi-process deployment of one application (<code>domainRoute</code>), deployment generation', '&ndash;', 'Yes'),
        ('Distributed transaction engines: DTM saga, TCC quantum settlement, Seata adapter', '&ndash;', 'Yes'),
        ('QService, its remote client (<code>quantumService</code> store), hosted push groups, prefab deployment', '&ndash;', 'Yes'),
        ('High-performance central quantum store', '&ndash;', 'Yes'),
        ('Official enhanced components: request idempotency, duplicate-submission guard, change tracking, partial updates, invocation logging, MyBatis writes, communication and identity (appframe-channels)', 'Public SPIs; runs correctly without the components', 'Yes'),
        ('Automatic parallel update scheduling (official scheduler)', 'Yes (default, replaceable via the <code>UpdateSchedulingProvider</code> SPI)', 'Yes'),
        ('Licence', 'Apache-2.0, no licence checks', 'Commercial'),
    ]
    body = ''.join(f'<tr><th scope="row">{a}</th><td>{b}</td><td>{c}</td></tr>' for a, b, c in rows)
    return ('<div class="table-wrap" role="region" aria-label="S++ Community and S++ Enterprise" tabindex="0"><table>'
            '<thead><tr><th scope="col">Capability</th><th scope="col">S++ Community</th><th scope="col">S++ Enterprise</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div>'
            '<p class="table-note">Business SPP and the APP/PHY language are the same in both editions. An APP/PHY feature that needs an Enterprise module compiles in Community and stops at start-up with a clear message naming the missing module. Limits exist only in the closed modules: Community generated code is never deliberately slowed, and Enterprise evaluation builds carry evaluation limits that Community does not have.</p>')


def editions():
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Editions</p><h1>S++ Community and S++ Enterprise.</h1>
<p class="lead">S++ Community is the open-source edition: the full compiler, the single-process runtime, the tools and the public extension interfaces. S++ Enterprise is the commercial edition: everything in Community plus distributed deployment, QService and the high-performance central quantum store. Both editions share the same reviewable language and the same machine-checked conservation.</p></div></section>

<section class="band"><div class="wrap"><p class="kicker">Comparison</p><h2>What each edition contains.</h2>
{editions_table()}
<p class="table-note"><strong>Plans and editions:</strong> S++ Community is free and open source (single process). S++ Enterprise features, distributed deployment with transaction coordinators and QService, are included in the PRO, ULTRA and TEAM plans. ULTRA and TEAM also include cloud containers. <a class="link-arrow" href="/pricing/">Pricing</a></p>
</div></section>

<section class="band band-white"><div class="wrap"><div class="grid grid-2">
<div class="card"><h3>S++ Community</h3><p>Write, compile, generate, test and run your own S++ in production with no metering and no account. One process can host several application domains and settle quanta in the same process. The generator is the one Enterprise uses, with every optimisation turned on. Formerly called the basic SDK; the source is at <a class="link-arrow" href="{GITHUB_BASIC}">github.com/lidonge/spp-basic</a> (to be renamed spp-community, with the old address redirecting).</p></div>
<div class="card"><h3>S++ Enterprise</h3><p>For applications that run as several processes, need distributed transaction coordination, or settle very high volumes: multi-process routing, the DTM, TCC and Seata transaction engines, QService and its client, deployment generation and the high-performance central quantum store. The business SPP does not change when you move from Community to Enterprise. <a class="link-arrow" href="mailto:{SALES_EMAIL}">{SALES_EMAIL}</a></p></div>
</div></div></section>

<section class="band"><div class="wrap"><p class="kicker">Versions</p><h2>One release train, calendar versions.</h2>
<p class="section-intro">Both editions share one version number in the form YY.MM.patch, for example 26.12.0. Patch releases contain fixes only. The December release of each year is a long-term support (LTS) release. Each feature release also has a codename, a bright star in alphabetical order; the first is <strong>S++ 26.12 &ldquo;Altair&rdquo;</strong>. The language specification is versioned separately as S++ Language 1.x, and each release states the language version it implements: 26.12 implements S++ Language 1.0, the first versioned language release. Enterprise support for an LTS release lasts 24 months.</p>
<div class="btn-row"><a class="btn btn-dark" href="/releases/26.12/">Release notes: S++ 26.12</a><a class="btn btn-outline" href="/pricing/">Pricing</a></div></div></section>
{cta_band('Need distributed deployment or QService?', 'Tell us about your workload and topology, and we will explain what S++ Enterprise adds.')}'''
    return document('Editions: S++ Community and S++ Enterprise | S++ (ServPP)', 'S++ Community is the open-source edition with the full compiler and the single-process runtime; S++ Enterprise adds distributed deployment, QService and the high-performance central quantum store.', body, 'product')


def release_status():
    """One switch: site_config.json key release_2612_date. null = Upcoming; an ISO date (YYYY-MM-DD) = Released on that date."""
    date = CONFIG.get('release_2612_date')
    if date:
        return True, date
    return False, None


def release_2612():
    released, date = release_status()
    if released:
        badge = f'<span class="badge badge-live">Released {date}</span>'
        intro = ('The first named release of S++, the first long-term support (LTS) release, and the first to implement a versioned language: '
                 f'S++ Language 1.0. Released on {date}. Items that were not ready in time move to a 26.12.x patch or to 27.01.')
    else:
        badge = '<span class="badge">Upcoming</span>'
        intro = ('The first named release of S++, the first long-term support (LTS) release, and the first to implement a versioned language: '
                 'S++ Language 1.0. It is not released yet; this page describes what it is planned to contain and will be updated when it ships. '
                 'Items not ready in time move to a 26.12.x patch or to 27.01.')
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Release notes &middot; {badge}</p><h1>S++ 26.12 &ldquo;Altair&rdquo;</h1>
<p class="lead">{intro}</p></div></section>

<section class="band"><div class="wrap"><p class="kicker">Editions</p><h2>Two editions, one release.</h2>
<p class="section-intro">26.12 is the first release with the two edition names: <strong>S++ Community</strong> (open source, formerly called the basic SDK) and <strong>S++ Enterprise</strong> (commercial). Distributed deployment, QService and the high-performance central quantum store move to Enterprise. The compiler stays whole and fully optimised in Community.</p>
{editions_table()}
<p class="table-note"><a class="link-arrow" href="/editions/">More about the editions</a></p></div></section>

<section class="band"><div class="wrap"><p class="kicker">Targets</p><h2>S++ is the source; Spring Boot and TypeScript are targets.</h2>
<p class="section-intro"><code>spp build --target spring-mybatis</code> and <code>--target ts-nest</code> emit a standalone Spring Boot and MyBatis project or a standalone NestJS and Kysely project from the unchanged S++ source, with the <code>.spptest</code> cases translated to JUnit or Vitest. Neither needs an S++ runtime library. Community runs them in one process with LOCAL transactions; distributed deployment is Enterprise. See <a class="link-arrow" href="/product/#targets">Emit targets</a> and <a class="link-arrow" href="/articles/whats-new-26-12/">What&rsquo;s new in 26.12</a>.</p></div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">Language</p><h2>Text operators.</h2>
<p class="section-intro">SPP has no string functions. 26.12 adds a small set of operators for text, available in both editions in calculations, checks and scenario conditions.</p>
{string_operator_table()}
<p class="table-note">Write <code>s&lt;i&gt; == t</code> with spaces: the lexer reads <code>&gt;=</code> and <code>==</code> greedily, so <code>s&lt;i&gt;==t</code> is a syntax error. Full rules: <a class="link-arrow" href="/reference/string-operators/">String operators reference</a>.</p></div></section>

<section class="band"><div class="wrap"><p class="kicker">Language</p><h2>Set and filter operators.</h2>
<p class="section-intro"><code>x in {{A, B, C}}</code>, array filters such as <code>lines[status == OPEN]</code>, projections and the exact aggregates <code>.sum</code>, <code>.min</code> and <code>.max</code> are expressions, not loops. Reference with compiled examples: <a class="link-arrow" href="/reference/set-operators/">Set and filter operators</a>.</p></div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">Runtime</p><h2>Transactions and clients.</h2>
<ul>
<li><strong>Parallel updates in Community.</strong> With APP <code>ordinaryUpdates: PARALLEL</code>, the official scheduler runs updates on disjoint participants concurrently, quantum updates first. A check or calculation between updates is a barrier, and the compiler warns with <code>SPP_PARALLEL_UPDATES_INTERLEAVED</code> when one splits an update run. Explicit <code>serial {{ }}</code> and <code>parallel {{ }}</code> groups are honoured exactly. Another scheduler can replace it through a public interface.</li>
<li><strong>Retry semantics.</strong> Business rejections keep their 4xx status and code. <code>503 SPP_INFRA_UNAVAILABLE</code> (nothing took effect) and <code>503 SPP_OUTCOME_UNKNOWN</code> (the attempt may still complete) both mean: retry with the same request key.</li>
<li><strong>No silent quantum fallback.</strong> A quantum store that only an Enterprise module implements never settles in the same-process journal; without the module, quantum operations fail with a clear message.</li>
<li><strong>TCC settlement (Enterprise).</strong> Cross-domain transfers as Try/Confirm/Cancel on the open-source DTM server: APP names the reserved columns and the compiler generates the three phases.</li>
</ul>
<p class="table-note">Details: <a class="link-arrow" href="/sdk/user-guide/">SDK user guide</a> &middot; <a class="link-arrow" href="/sdk/technical-services/">Technical services</a></p></div></section>

<section class="band"><div class="wrap"><p class="kicker">Versioning</p><h2>How releases are named.</h2>
<ul>
<li>Version numbers are YY.MM.patch and shared by the compiler, both runtimes, the Enterprise modules and the website. Artifacts and tags use numbers only, for example 26.12.0.</li>
<li>Patch releases contain fixes only and keep the codename.</li>
<li>The .12 release each year is LTS. Enterprise LTS support: 24 months. Other releases are supported until the next release.</li>
<li>Codenames are bright stars in alphabetical order: Altair, then Bellatrix, Capella and so on.</li>
<li>The language specification is versioned separately as S++ Language 1.x; the release notes state which version a release implements. 26.12 implements <strong>S++ Language 1.0</strong>, the first versioned language release.</li>
</ul></div></section>
{cta_band('Questions about 26.12?', 'Write to us about the editions, upgrades or support.')}'''
    title = 'S++ 26.12 "Altair" release notes' + (f' (released {date})' if released else ' (upcoming)') + ' | S++ (ServPP)'
    desc = ('Release notes' if released else 'Upcoming release notes') + ' for S++ 26.12 "Altair", the first LTS release: S++ Community and S++ Enterprise editions, the new text operators, parallel updates in Community and retry semantics.'
    return document(title, desc, body, 'resources')


def releases_index():
    released, date = release_status()
    badge = f'<span class="badge badge-live">Released {date}</span>' if released else '<span class="badge">Upcoming</span>'
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Releases</p><h1>S++ releases.</h1>
<p class="lead">Versions are YY.MM.patch and shared by both editions. Each feature release has a star codename; the December release is LTS.</p></div></section>
<section class="band"><div class="wrap"><div class="table-wrap" role="region" aria-label="Releases" tabindex="0"><table>
<thead><tr><th scope="col">Version</th><th scope="col">Codename</th><th scope="col">Status</th></tr></thead>
<tbody><tr><th scope="row"><a class="link-arrow" href="/releases/26.12/">26.12</a></th><td>Altair (LTS)</td><td>{badge}</td></tr></tbody></table></div>
<div class="btn-row"><a class="btn btn-dark" href="/releases/26.12/">Release notes: S++ 26.12</a><a class="btn btn-outline" href="/get-started/">Get started</a></div></div></section>'''
    return document('Releases | S++ (ServPP)', 'Release list for S++ (ServPP): versions, codenames and status.', body, 'resources')


def sdk_index():
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">SDK</p><h1>SDK documentation.</h1>
<p class="lead">Manuals for S++ Community and the S++ Enterprise communication services.</p></div></section>
<section class="band"><div class="wrap"><div class="grid grid-3">
<article class="card"><h3>User guide</h3><p>CLI, operators, rules of placement, quantum stores and client retries.</p><p><a class="link-arrow" href="/sdk/user-guide/">SDK user guide</a></p></article>
<article class="card"><h3>Technical services</h3><p>Built-in technical services, idempotency and web ingress status codes.</p><p><a class="link-arrow" href="/sdk/technical-services/">Technical services</a></p></article>
<article class="card"><h3>Communication services</h3><p>The integration manual for the S++ Enterprise <code>appframe-channels</code> module.</p><p><a class="link-arrow" href="/sdk/communication-services/">Communication services</a></p></article>
<article class="card"><h3>Validation</h3><p>Validation records of the imported SDK.</p><p><a class="link-arrow" href="/sdk/validation/">Validation</a></p></article>
</div><div class="btn-row"><a class="btn btn-dark" href="/get-started/">Get started</a><a class="btn btn-outline" href="/tutorial/">Tutorial</a></div></div></section>'''
    return document('SDK documentation | S++ (ServPP)', 'Index of the S++ SDK manuals: user guide, technical services, communication services and validation.', body, 'resources')


def get_started():
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Get started</p><h1>Get S++.</h1>
<p class="lead">S++ Community is open source (Apache-2.0). Writing, compiling, testing and running your own S++ needs no account.</p></div></section>

<section class="band"><div class="wrap"><div class="grid grid-3">
<article class="card"><span class="num">01</span><h3>Install JDK 25</h3><p>The S++ toolchain and the generated code run on JDK 25 (Temurin or any JDK 25 distribution).</p></article>
<article class="card"><span class="num">02</span><h3>Get S++ Community</h3><p>Clone the source from GitHub and follow its README to build the CLI. The repository keeps the name spp-basic until the planned rename to spp-community.</p><p><a class="btn btn-dark" href="{GITHUB_BASIC}">S++ Community on GitHub</a></p></article>
<article class="card"><span class="num">03</span><h3>Try the examples</h3><p>The examples repository holds Petstore, bank deposit, CardDemo, GENAPP and the exchange demo, each with source and tests.</p><p><a class="btn btn-outline" href="{GITHUB_EXAMPLES}">Examples on GitHub</a></p></article>
</div></div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">Platform</p><h2>Sign in from the command line or the editor.</h2>
<p class="section-intro">The ServPP platform at <a href="https://platform.servpp.top">platform.servpp.top</a> issues SDK sign-in through a device flow: the CLI or editor plugin shows a short code, you open the platform in your browser, check that the code matches and approve the device. Conversion plans and credit packs are managed there; see <a href="/pricing/">Pricing</a>. S++ Community itself does not need a platform account.</p>
<div class="btn-row"><a class="btn btn-dark" href="https://platform.servpp.top/login">Open the platform</a><a class="btn btn-outline" href="/pricing/">Pricing</a><a class="btn btn-outline" href="/editions/">Community and Enterprise</a></div></div></section>

<section class="band"><div class="wrap"><p class="kicker">Learn</p><h2>Cheat sheet, book and manuals.</h2>
<div class="grid grid-3">
<article class="card"><h3>Cheat sheet</h3><p>The compact language reference in the Guide, with the text, set and filter operator references.</p><p><a class="link-arrow" href="/guide/">Guide</a> &middot; <a class="link-arrow" href="/reference/string-operators/">String operators</a> &middot; <a class="link-arrow" href="/reference/set-operators/">Set and filter operators</a></p></article>
<article class="card"><h3>The book</h3><p>The English book on business modelling, language mechanisms and engineering practice.</p><p><a class="link-arrow" href="/book/">Read the book</a></p></article>
<article class="card"><h3>Tutorial and SDK manuals</h3><p>A first scenario, then the user guide and technical services.</p><p><a class="link-arrow" href="/tutorial/">Tutorial</a> &middot; <a class="link-arrow" href="/sdk/">SDK manuals</a></p></article>
</div></div></section>
{cta_band('Need help getting started?', 'Write to us and we will point you to the right material.')}'''
    return document('Get started | S++ (ServPP)', 'How to get S++: JDK 25, the S++ Community source on GitHub, platform sign-in by device flow, the guide, the book and the SDK manuals.', body, 'get-started')


def contact():
    rows = [
        (SALES_EMAIL, 'Sales: S++ Enterprise, conversion projects and evaluations'),
        (SUPPORT_EMAIL, 'Support: questions about using S++ and the platform'),
        (INVESTORS_EMAIL, 'Investors'),
        (BILLING_EMAIL, 'Billing: orders and refund requests (see the Refund Policy)'),
        (PRIVACY_EMAIL, 'Privacy: data requests (see the Privacy Policy)'),
    ]
    items = ''.join(f'<tr><th scope="row"><a href="mailto:{a}">{a}</a></th><td>{b}</td></tr>' for a, b in rows)
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Contact</p><h1>Contact ServPP.</h1>
<p class="lead">ServPP is operated by AetherHome LLC. Pick the address that fits your question.</p></div></section>
<section class="band"><div class="wrap"><div class="table-wrap" role="region" aria-label="Contact addresses" tabindex="0"><table>
<thead><tr><th scope="col">Address</th><th scope="col">For</th></tr></thead><tbody>{items}</tbody></table></div>
<p class="table-note">Public code issues and discussions: <a href="{GITHUB_BASIC}">S++ Community</a>, <a href="{GITHUB_EXAMPLES}">examples</a>.</p></div></section>'''
    return document('Contact | S++ (ServPP)', 'Contact addresses for ServPP: sales, support, investors, billing and privacy.', body, 'contact')


def credit_card():
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Open source &middot; Apache-2.0</p><h1>An open credit card platform. S++ is the requirement.</h1>
<p class="lead">An issuer-side credit card platform written in S++ and mapped to BIAN 14.0. There is no separate rule catalogue to keep in step with the code: the S++ sources are the requirements, concise enough for a business reviewer to read. S++ is the language of value, and this is what it looks like in a regulated, value-moving industry.</p>
<div class="btn-row"><a class="btn btn-primary" href="{GITHUB_CREDIT_CARD}">spp-credit-card on GitHub</a><a class="btn btn-outline" href="/get-started/">Get S++ Community</a></div></div></section>

<section class="band"><div class="wrap"><p class="kicker">Status</p><h2>Runs today on S++ Community.</h2>
<div class="grid grid-3">
<div class="card"><div class="stat">269</div><p class="stat-label">native S++ tests, built and run in CI against the public S++ Community SDK</p></div>
<div class="card"><div class="stat">BIAN 14.0</div><p class="stat-label">service landscape; Card Transaction Tracking replaces the earlier Credit Card Position Keeping domain</p></div>
<div class="card"><div class="stat">Apache-2.0</div><p class="stat-label">licence; third-party sources keep their own, listed in the licence register</p></div></div>
<p class="section-intro" style="margin-top:24px">Runs today on S++ Community (native): 16 domain packages, 111 scenarios and 269 native tests. The same 269 tests also pass on the TypeScript target (Node 22 with PostgreSQL 16) and on the Spring Boot with MyBatis target (H2 and PostgreSQL 16, none skipped). The S++ Enterprise deployment is planned, not yet available.</p></div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">Scope</p><h2>Issuer side, end to end.</h2>
<ul>
<li>Card accounts, authorization decisions, transaction posting, statements, interest, fees, payments, disputes, delinquency and rewards. Acquiring, terminals, switching and network operation are out of scope.</li>
<li><strong>Two conservation spaces.</strong> The credit line and the money are separate spaces. Authorization hold, release, posting, payment, fees and interest are transfers in those spaces, and a reversal is the reverse transfer.</li>
<li><strong>Rule sources.</strong> The public AWS CardDemo (Apache-2.0), already converted to S++ (<a href="/demos/#carddemo">CardDemo evidence</a>), Apache Fineract concepts, and US Regulation Z (12 CFR 1026) with the Credit CARD Act, designed from the regulation text.</li>
<li>Deliberate departures from CardDemo behaviour are documented in the repository.</li></ul>
<div class="btn-row"><a class="btn btn-dark" href="{GITHUB_CREDIT_CARD}">Browse the source</a><a class="btn btn-outline" href="/product/">The language</a><a class="btn btn-outline" href="/editions/">Editions</a></div></div></section>
{cta_band('Build on it, or talk to us.', 'Use the platform as a reference, contribute, or ask how S++ Enterprise fits a card issuer.')}'''
    return document('Open credit card platform | S++ (ServPP)', 'An open-source, Apache-2.0 issuer-side credit card platform written in S++ and mapped to BIAN 14.0. S++ is the requirement: 16 domain packages, 111 scenarios and 269 native tests on S++ Community.', body, 'credit-card')


def string_operator_table():
    rows = [
        ('<code>a + b</code>', 'Concatenation. One side is text; the other may be text, a number or a character. Numbers convert as in Java (a decimal keeps its scale and may print as <code>1E+3</code>).', 'null joins as empty text'),
        ('<code>a ~= b</code>', 'Equality with ASCII letters A&ndash;Z compared case-insensitively; everything else as <code>==</code>.', 'as <code>==</code>'),
        ('<code>&lt; &lt;= &gt; &gt;=</code>', 'Order text by code point after padding with spaces (unchanged). Collation belongs in APP.', 'null rejects with <code>SPP_TEXT_NULL</code>'),
        ('<code>s.length</code>', 'Number of Unicode code points.', 'null is 0'),
        ('<code>s.isDigital</code>', 'True for a plain ASCII decimal <code>-?d+(.d+)?</code>: no spaces, no <code>+</code>, no exponent, no grouping.', 'null and empty text are false'),
        ('<code>#s</code>', 'The exact decimal value of the text, usable directly in arithmetic: <code>#s + 10</code>, <code>#a * #b</code>. <code>#</code> binds tighter than arithmetic operators.', 'not a number rejects with <code>SPP_TEXT_NOT_NUMBER</code>'),
        ('<code>s&lt;i&gt;</code>, <code>s&lt;i:j&gt;</code>, <code>s&lt;i:&gt;</code>, <code>s&lt;:j&gt;</code>', 'One character, or the part from i up to (not including) j, a suffix or a prefix. Zero-based, in code points; the result is text.', 'out of range rejects with <code>SPP_TEXT_RANGE</code>'),
        ('<code>a in b</code>', 'If b is text: a is part of b. If b is an array of numbers, text, characters or enum values: a is a member (numbers compare by value).', 'null text is empty; a null array has no members'),
    ]
    body = ''.join(f'<tr><th scope="row">{a}</th><td>{b}</td><td>{c}</td></tr>' for a, b, c in rows)
    return ('<div class="table-wrap" role="region" aria-label="S++ text operators" tabindex="0"><table>'
            '<thead><tr><th scope="col">Operator</th><th scope="col">Meaning</th><th scope="col">null and errors</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div>')


SNIPPET_TEXT = '''Enum RejectionCode { INVALID_PERCENTAGE }
Role Pct { String text; decimal(40,0,DOWN) base; decimal(40,0,DOWN) amount; }

atomic check validPercentage(Pct) {
    require(pct.text.isDigital, RejectionCode.INVALID_PERCENTAGE);
    require(#pct.text >= 0 && #pct.text <= 100 && (#pct.text).roundDown(2) == #pct.text,
            RejectionCode.INVALID_PERCENTAGE);
}

atomic calculate applyPercentage(Pct) { pct.amount = (pct.base * #pct.text / 100).ceil; }'''


def string_operators():
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Language reference</p><h1>String operators.</h1>
<p class="lead">SPP has no string functions. Text is handled with a few operators, defined here. They are part of S++ Language 1.0, implemented from release 26.12, and are available in S++ Community and S++ Enterprise alike.</p></div></section>

<section class="band"><div class="wrap"><p class="kicker">Operators</p><h2>The operators and their rules.</h2>
{string_operator_table()}
<div class="split" style="margin-top:28px"><div><h3>General rules</h3><ul>
<li>Lengths and indexes count Unicode code points. Nothing depends on the locale; only ASCII letters are case-folded.</li>
<li>The operators are allowed in calculations, checks and scenario conditions. In a quantum transfer amount, in a quantum service and in APP expressions they are compile errors.</li>
<li>An undefined result is a rejection, never a leaked Java exception: <code>SPP_TEXT_NOT_NUMBER</code>, <code>SPP_TEXT_RANGE</code> or <code>SPP_TEXT_NULL</code>. The transaction rolls back as for any rejection.</li>
<li>Assigning <code>#s</code> to an integer type rejects with <code>SPP_TEXT_NOT_NUMBER</code> if the text has a fraction. Integer division still needs <code>.floor</code>.</li>
<li>There are no negative indexes and no truncation: test <code>s.length &gt;= 3 &amp;&amp; s&lt;:3&gt; == PREFIX</code> for a prefix.</li>
</ul></div>
<div>{code(SNIPPET_TEXT, 'SPP: validating and using a percentage held as text')}</div></div></div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">Syntax</p><h2>Substrings and comparisons.</h2>
<ul>
<li>A substring follows a primary expression: a name, a literal, a call or a parenthesised expression, for example <code>(a + b)&lt;1&gt;</code>.</li>
<li>An index may use additive arithmetic (<code>+ - * / %</code>, signs, <code>#</code>, names and literals). Anything else needs parentheses: <code>s&lt;(c ? 1 : 2)&gt;</code>.</li>
<li><code>a &lt; b &amp;&amp; c &gt; -1</code> and <code>x ? a &lt; b : c &gt; -d</code> remain comparisons. Where both readings parse, such as <code>s&lt;i&gt; + t</code>, the substring reading is chosen, because the other would compare booleans by size, which S++ rejects.</li>
<li><strong>Pitfall:</strong> write <code>s&lt;i&gt; == t</code> with spaces. The lexer reads <code>&gt;=</code> and <code>==</code> greedily, so <code>s&lt;i&gt;==t</code> is a syntax error.</li>
<li><code>in</code> is a contextual keyword and can still be used as a name. Square brackets remain for arrays only.</li>
</ul></div></section>

<section class="band"><div class="wrap"><p class="kicker">Diagnostics</p><h2>Warnings and what is left out.</h2>
<ul>
<li><code>SPP_TEXT_NUMBER_UNGUARDED</code> warns when <code>#s</code> is used without an <code>s.isDigital</code> guard.</li>
<li><code>SPP_TEXT_DECIMAL_CONCAT</code> warns when a decimal is joined into text; format amounts for people in APP instead.</li>
<li>The older named functions <code>isAsciiDigits</code> and <code>parseUnsignedInteger</code> are retired; use <code>s.isDigital</code> and <code>#s</code>.</li>
<li>Not provided: split, trim, upper and lower case, blank tests, regular expressions, formatting and full Unicode case folding. Display formatting belongs in APP.</li>
</ul>
<div class="btn-row"><a class="btn btn-dark" href="/releases/26.12/">Release notes: S++ 26.12</a><a class="btn btn-outline" href="/tutorial/">Tutorial</a><a class="btn btn-outline" href="/guide/">Language guide</a></div></div></section>'''
    return document('String operators | S++ language reference', 'Reference for the S++ text operators: concatenation, case-insensitive equality, text to decimal, substrings, membership, length and digit tests.', body, 'resources')


SNIPPET_SETS = '''domain orders;
Enum Status { OPEN, PAID, VOID }
const int LIMIT = 2;
Role Line short line { Status status; int qty; decimal(12,2) amount; String code; }
Role Order {
    Status state;
    String kind;
    int qty;
    decimal(12,2) openTotal;
    int openCount;
    boolean anyOpen;
    boolean noneVoid;
    decimal(12,2) biggest;
    String firstOpenCode;
    boolean stateInSet;
    boolean kindKnown;
    boolean qtyInSet;
}

atomic calculate summarize(Order, Line[]) {
    order.openTotal = lines[status == Status.OPEN].amount.sum;
    order.openCount = lines[status == Status.OPEN].length;
    order.anyOpen = lines[status == Status.OPEN].exists;
    order.noneVoid = lines[status == Status.VOID].empty;
    if (order.anyOpen) {
        order.biggest = lines[status == Status.OPEN].amount.max;
        order.firstOpenCode = lines[status == Status.OPEN].first.code;
    }
}

atomic calculate classify(Order) {
    order.stateInSet = order.state in {Status.OPEN, Status.PAID};
    order.kindKnown = order.kind not in {"retail", "wholesale"};
    order.qtyInSet = order.qty in {1, LIMIT, 7};
}

readonly Scenario summarizeOrder = summarize;
readonly Scenario classifyOrder = classify;'''

SNIPPET_NULLS = '''domain shop;
Enum Kind { FEE, TAX }
Role Detail short detail { Kind kind; decimal(12,2) total; }
Role Item short item { String sku; String note; Date due; decimal(12,2) amount; int qty; Detail[] details; }
Role Cart short cart { String owner; decimal(12,2) fees; int unnoted; boolean hasGap; Item[] items; }

atomic calculate markGaps(Cart) {
    cart.unnoted = cart.items[note == null].length;
    cart.hasGap = cart.items[due == null].exists;
}

atomic calculate priceItem(Item) { item.amount = item.qty * 2.00; }
atomic calculate priceAll(Cart) {
    for (Item i : cart.items) { priceItem(i); }
}

atomic calculate feesByLoop(Cart) {
    for (Item i : cart.items) {
        cart.fees += i.details[kind == Kind.FEE].total.sum;
    }
}'''


def set_operators():
    rows = [
        ('<code>x in {A, B, C}</code>, <code>x not in {A, B, C}</code>', 'Membership of a scalar in a set of constants: enum values, literals or named constants of the type of x. A mixed set or a non-constant element is a compile error. Emitted as the equality chain you would write by hand; there is no run-time set object.'),
        ('<code>xs[cond]</code>', 'The elements of an array that satisfy the condition. Inside the brackets a bare name is a field of the element and <code>==</code> is the only equality. The condition must be boolean. A local with the same name as an element field is a compile error.'),
        ('<code>.first</code>, <code>.last</code>', 'One element, or no value when nothing matches. <code>xs[cond].first.code</code> is the field of the first match.'),
        ('<code>.exists</code>, <code>.empty</code>, <code>.length</code>', 'Whether any element matches, whether none does, and how many do.'),
        ('<code>xs.f</code>, <code>xs[cond].f</code>', 'Projection: the values of field f as an array.'),
        ('<code>.sum</code>', 'Exact decimal sum of a numeric projection; 0 when nothing matches; a null field counts as 0.'),
        ('<code>.min</code>, <code>.max</code>', 'Smallest or largest value of a numeric projection; no value when nothing matches, so guard with <code>.exists</code>.'),
        ('<code>xs[f == null]</code>, <code>xs[f != null]</code>', 'Elements whose text, date or enum field has no value, or has one. A numeric field is never null: an unset number reads 0, so <code>xs[amount != null]</code> is always true.'),
    ]
    table = ''.join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>' for a, b in rows)
    body = f"""
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Language reference</p><h1>Set and filter operators.</h1>
<p class="lead">Membership in a constant set, filters over arrays, projections and exact aggregates are expressions, not loops. A chain of filter and member compiles to one loop with no intermediate array. They are part of S++ Language 1.0, implemented from release 26.12, in S++ Community and S++ Enterprise alike.</p></div></section>

<section class="band"><div class="wrap"><p class="kicker">Operators</p><h2>The forms and their rules.</h2>
<div class="table-wrap" role="region" aria-label="S++ set and filter operators" tabindex="0"><table>
<thead><tr><th scope="col">Form</th><th scope="col">Meaning</th></tr></thead>
<tbody>{table}</tbody></table></div>
<p class="table-note">An array member (<code>length</code>, <code>first</code>, <code>last</code>, <code>exists</code>, <code>empty</code>, <code>sum</code>, <code>min</code>, <code>max</code>) wins over an element field of the same name. Assigning no value to a number is a business rejection, so guard <code>.min</code>, <code>.max</code> and <code>.first.field</code> with <code>.exists</code>.</p></div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">Example</p><h2>Totals, counts and membership.</h2>
<div class="split"><div><p>Two calculations over an order and its lines. <code>summarize</code> reads the open lines once for each result; <code>classify</code> tests an enum value, a text and a number against constant sets. The last guard matters: <code>.max</code> and <code>.first</code> have no value on an empty match.</p></div>
<div>{code(SNIPPET_SETS, 'SPP: set membership, filters and aggregates')}</div></div></div></section>

<section class="band"><div class="wrap"><p class="kicker">Absent lists</p><h2>Null tests, empty lists and two levels.</h2>
<div class="split"><div><p>A list that a request leaves out is an empty list, not null, and so is a list inside a list element, so <code>for</code>, filters, <code>.length</code> and <code>.sum</code> see no elements and need no guard. A calculate called from a loop takes the loop element as an argument. A total over two list levels is a loop over the outer list with a filter over the inner one; a chain does not run through an array-valued field.</p></div>
<div>{code(SNIPPET_NULLS, 'SPP: null tests, per-element calls and two list levels')}</div></div>
<div class="btn-row"><a class="btn btn-dark" href="/releases/26.12/">Release notes: S++ 26.12</a><a class="btn btn-outline" href="/tutorial/">Tutorial</a><a class="btn btn-outline" href="/reference/string-operators/">String operators</a></div></div></section>"""
    return document('Set and filter operators | S++ language reference', 'Reference for the S++ set membership, array filter, projection and aggregate operators: in, filter brackets, first, last, exists, empty, length, sum, min and max.', body, 'resources')



# ---------------------------------------------------------------- SEO landing pages

def faq_section(items):
    """FAQ cards plus FAQPage structured data. Returns (body_html, head_html)."""
    cards = ''.join(f'<div class="card"><h3>{q}</h3><p>{a}</p></div>' for q, a in items)
    entities = [{'@type': 'Question', 'name': html.unescape(re.sub(r'<[^>]+>', '', q)),
                 'acceptedAnswer': {'@type': 'Answer', 'text': html.unescape(re.sub(r'<[^>]+>', '', a))}} for q, a in items]
    data = json.dumps({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': entities},
                      ensure_ascii=False).replace('<', '\\u003c')
    # The extra attribute keeps the build's structured-data rewrite from stripping this block.
    head = f'<script data-faq type="application/ld+json">{data}</script>'
    body = f'<section class="band band-white" id="faq"><div class="wrap"><p class="kicker">FAQ</p><h2>Questions we are asked.</h2><div class="grid grid-2">{cards}</div></div></section>'
    return body, head


def related(current):
    links = {
        'cobol': ('/cobol-to-java/', 'COBOL to Java conversion tool'),
        'ai': ('/ai-legacy-migration/', 'legacy code migration using AI'),
        'cics': ('/cics-db2-migration/', 'CICS to Java migration'),
    }
    items = ''.join(f'<li><a class="link-arrow" href="{u}">{t}</a></li>' for k, (u, t) in links.items() if k != current)
    items += '<li><a class="link-arrow" href="/conversion/">Legacy conversion method and evidence</a></li><li><a class="link-arrow" href="/product/testing/">Testing and difftest</a></li><li><a class="link-arrow" href="/demos/">Live COBOL conversion demos</a></li>'
    return f'<section class="band"><div class="wrap"><p class="kicker">Related</p><h2>Keep reading.</h2><ul>{items}</ul></div></section>'


SNIPPET_COBOL_LIMIT = '''COMPUTE WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT
                    - ACCT-CURR-CYC-DEBIT
                    + DALYTRAN-AMT'''

SNIPPET_SPP_LIMIT = '''long exposure = (postingFacts.cycleCredit - postingFacts.cycleDebit + postingFacts.amount) % CATEGORY_MODULUS;
if (postingFacts.expired) {
    postingPlan.outcome = PostingOutcome.EXPIRED;
} else if (exposure > postingFacts.creditLimit) {
    postingPlan.outcome = PostingOutcome.OVER_LIMIT;
}'''

SNIPPET_ROUNDING = '''Role AccrualBasis {
    decimal(15,2) amount;
    decimal(15,2) unit;
}
Role AccrualResult {
    decimal(15,0,DOWN) qualifiedUnits;
}
atomic calculate accrue(AccrualBasis, AccrualResult) {
    accrualResult.qualifiedUnits = accrualBasis.amount / accrualBasis.unit;
}'''

SNIPPET_ADMIN_MENU = '''atomic calculate assessAdminMenuOption(AdminMenuOption, MenuOptionResult) {
    if (adminMenuOption.option < 1 || adminMenuOption.option > ADMIN_MENU_OPTION_COUNT) {
        menuOptionResult.outcome = MenuOptionOutcome.INVALID;
    } else {
        menuOptionResult.outcome = MenuOptionOutcome.ACCEPTED;
    }
}'''

SNIPPET_PHY_JDBC = '''repository journalRecords {
    adapter jdbcObjectRepository;
    config appDdlTables = true;
    config datasourceUrl = "jdbc:h2:mem:carddemo;DB_CLOSE_DELAY=-1";
    config driverClassName = "org.h2.Driver";
}'''


def cobol_to_java():
    faq_items = [
        ('COBOL to Java conversion tool open source: is there one?',
         'Not as a standalone COBOL converter. S++ Community is open source (Apache-2.0): the full compiler that generates Java from S++, the single-process runtime, <code>.spptest</code> tests and difftest, with no account and no licence checks. The COBOL conversion toolkit itself is part of conversion projects and is not published or sold separately. The converted CardDemo and GENAPP samples, with their source and difftest evidence, are public.'),
        ('Is S++ a COBOL to Java converter, and how is it different from a line-by-line one?',
         'It converts COBOL, but we do not translate line by line. The business rules of each COBOL program are rewritten as S++ business code, and the S++ compiler generates the Java. Technical access (files, SQL, CICS) is declared separately in APP and PHY files, so it does not clutter the business code.'),
        ('What is the COBOL to Java migration approach?',
         'Fix the interfaces first, draft the business rules of each section as S++ with the compiler as the first gate, then compare the result with the running COBOL in difftest and accept by classified result. The compiler generates the Java. See <a href="/conversion/">legacy conversion</a>.'),
        ('How do you prove the Java behaves like the COBOL?',
         'Difftest runs the original program and the converted code on the same cases and compares outputs, records, COMMAREA bytes and abend codes. Every difference is classified; nothing is accepted on an unclassified difference. For the public samples, 3,558 CardDemo cases and 746 GENAPP operations show 0 differences.'),
        ('Does it handle COBOL decimal arithmetic and rounding?',
         'Yes, by making the rule explicit: precision, scale and rounding mode are declared on the S++ result. Legacy width behaviour, such as truncation into a fixed-size field, is reproduced and checked by difftest rather than silently changed.'),
        ('What happens to copybooks?',
         'The conversion toolkit resolves copybooks, including <code>COPY REPLACING</code>, <code>REDEFINES</code>, <code>OCCURS</code> and level-88 conditions. Fixed-length record and COMMAREA layouts are kept at the technical boundary and compared byte for byte.'),
        ('Does my COBOL source leave my machines?',
         'No. Customer source stays on the customer&rsquo;s own machines.'),
    ]
    faq_body, faq_head = faq_section(faq_items)
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Conversion / COBOL to Java</p><h1>Convert COBOL to concise code, and prove it behaves the same.</h1>
<p class="lead">S++ is a COBOL to Java conversion tool that works in two steps. The business rules become S++ code that people can read and review; the S++ compiler then generates the Java. Every converted program is compared with the running original, so equivalence is a test result, not a promise.</p></div></section>

<section class="band"><div class="wrap"><p class="kicker">What this is</p><h2>A COBOL to Java converter that does not translate line by line.</h2>
<p class="section-intro">The pipeline is COBOL, then S++ business code, then generated Java. It is not a direct COBOL-to-Java line translator, and that is the point. A line-by-line translation carries the structure of the original program into Java: working storage, paragraph flow, file handling. S++ keeps only what the business needs.</p>
<ol class="flow">
<li><strong>Business rules go into SPP.</strong> Validation order, lookups, calculations and outcomes are written once, in business terms.</li>
<li><strong>Technical access goes into APP and PHY.</strong> Files, SQL, queues and runtime settings are declared in separate files, not mixed into the rules.</li>
<li><strong>The compiler generates Java.</strong> The generated services are deterministic output of the S++ compiler, not hand-written.</li>
<li><strong>The original is the answer key.</strong> The COBOL runs on the same cases and the results are compared. See <a class="link-arrow" href="/product/testing/">testing and difftest</a>.</li>
</ol>

</div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">Output</p><h2>What the converted code looks like.</h2>
<p class="section-intro">One statement from the public AWS CardDemo posting job. The COBOL computes the credit-limit basis in an 11-digit receiving field; the S++ states the receiving width explicitly and gives expiry priority when both checks fail.</p>
<div class="split"><div>{code(SNIPPET_COBOL_LIMIT, 'COBOL: CBTRN02C')}</div><div>{code(SNIPPET_SPP_LIMIT, 'S++: SPP business code')}</div></div>

<div class="table-wrap" role="region" aria-label="COBOL and S++ line counts" tabindex="0"><table>
<thead><tr><th scope="col">Public sample</th><th scope="col" class="num">COBOL lines</th><th scope="col" class="num">S++ lines</th></tr></thead>
<tbody>
<tr><th scope="row">CardDemo CBTRN02C (daily posting)</th><td class="num">731</td><td class="num">102</td></tr>
<tr><th scope="row">CardDemo COADM01C (admin menu)</th><td class="num">288</td><td class="num">19</td></tr>
<tr><th scope="row">GENAPP, all 31 programs</th><td class="num">8,982</td><td class="num">850</td></tr>
</tbody></table></div>

<p class="table-note">Physical lines, whole COBOL files against the corresponding S++ files. GENAPP also has 73 shared S++ lines, 7 APP lines, 58 lines of message resources and 77 lines of counter and queue configuration; the Java adapter and test harness used during migration are counted separately. Line counts describe these samples only.</p></div></section>

<section class="band"><div class="wrap"><p class="kicker">Proof</p><h2>Our COBOL to Java migration approach: how equivalence is shown.</h2>
<p class="section-intro">Difftest runs the original COBOL and the converted S++ on the same cases. It compares outputs, records, COMMAREA bytes and abend codes, and every difference is classified as intentional, converter defect, approved, or environment limit. Accepted cases are exported as <code>.spptest</code> tests, so the converted system can be tested without the COBOL.</p>
<div class="grid grid-2">
<div class="card"><h3>AWS CardDemo (Apache-2.0)</h3><p>44 programs converted. 3,558 difftest cases against the COBOL original, 0 differences. 4,404 exported <code>.spptest</code> tests pass on S++. <a class="link-arrow" href="/conversion/#carddemo">Case study</a></p></div>
<div class="card"><h3>IBM GENAPP (EPL-2.0)</h3><p>All 31 programs converted. 746 compared operations (714 cases and four 8-step lifecycles), 0 differences. Each comparison covers the full 32,500-byte COMMAREA, the abend code and the database tables. <a class="link-arrow" href="/demos/#genapp">Live demo</a></p></div>
</div>

<p class="table-note">What is not yet shown: z/OS EBCDIC bytes, real Db2 locking behaviour, CICS region scheduling and performance are left to the target environment. IMS DL/I programs are delivered as rule specifications. Per-program data and downloads: <a class="link-arrow" href="/performance/">performance and test data</a>.</p>

</div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">COBOL specifics</p><h2>Decimals, rounding and copybooks.</h2>
<div class="grid grid-2">
<div class="card"><h3>Decimals and rounding</h3><p>In S++ the precision, scale and rounding mode are declared on the result, and ordinary division is used in the calculation. If a calculation may lose digits and no mode is declared, the compiler warns and uses <code>DOWN</code>.</p>
{code(SNIPPET_ROUNDING)}

<p>Legacy width behaviour is kept and then tested: a COMPUTE into an 11-digit field, interest truncated to cents per category, and a value of 32,348 truncated to 2,348 in an S9(4) COMP field under IBM&rsquo;s default TRUNC(STD) are all reproduced and compared with the original.</p>

</div>
<div class="card"><h3>Copybooks and record layouts</h3><p>The conversion toolkit handles copybooks including <code>COPY REPLACING</code>, <code>REDEFINES</code>, <code>OCCURS</code> and level-88 conditions, in fixed and variable source formats, and follows <code>CALL</code> chains.</p>

<p>Fixed-length layouts stay at the technical boundary. CardDemo has 62 copybooks and its indexed files map to them record by record (for example the 300-byte account file to CVACT01Y); GENAPP has 13. The business layer works on roles and enums, and difftest compares the fixed-length bytes.</p>

</div>
</div></div></section>

<section class="band"><div class="wrap"><p class="kicker">Open edition</p><h2>COBOL to Java conversion tool open source: what is open and what is not.</h2>
<p class="section-intro">S++ Community is Apache-2.0: the compiler that generates the Java, the runtime, <code>.spptest</code> and difftest tools. You can write, compile, test and run your own S++ in production with no metering. The COBOL conversion toolkit is part of conversion projects and is not published or sold separately. See <a class="link-arrow" href="/editions/">Community and Enterprise</a>.</p>

</div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">Try it</p><h2>Three ways to start.</h2>
<ol class="flow">
<li><strong>Run the demos.</strong> Open converted CardDemo or GENAPP and read the S++ beside the COBOL.</li>
<li><strong>Read the evidence.</strong> Per-case reports, <code>.spptest</code> suites and the commands to re-run them are in the public repository.</li>
<li><strong>Send us one program.</strong> Tell us language, size and constraints; the work runs on your machines.</li>
</ol>
<div class="btn-row">{demo_buttons('/demo/carddemo/', CARDDEMO_SOURCE, 'Try CardDemo', primary=False)}<a class="btn btn-dark" href="/conversion/">How conversion works</a></div></div></section>
{faq_body}
{related('cobol')}
{cta_band('Have COBOL to convert?', 'Tell us the size and constraints. We will explain how verifiable conversion would run on your own machines.')}'''
    return document('COBOL to Java Conversion Tool, Verified by Difftest | S++',
                    'COBOL to Java conversion tool: a COBOL to Java converter that turns business rules into concise S++, generates Java and proves the same behaviour by difftest. Open source COBOL to Java conversion tool question answered: S++ Community.',
                    body, 'conversion', faq_head)


def ai_legacy_migration():
    faq_items = [
        ('Is legacy code migration using AI reliable, and can AI convert COBOL to Java?',
         'Not on its own. In our CardDemo conversion, drafts often had the right validation order but mixed in Java, used the wrong code tables or misjudged key widths, and were corrected or rewritten before they passed difftest. An LLM is useful as a drafter when something else decides whether the draft is right.'),
        ('What is COBOL to Java conversion using AI, and where is it deterministic?',
         'AI drafts sections of business code; everything that decides acceptance is deterministic: the compiler that generates the Java, the tests and the comparison with the running original.'),
        ('COBOL modernization AI: is it safe without tests against the original?',
         'We would not accept it. COBOL modernization AI work needs the original program as the answer key, because the failures that matter are behavioural and often invisible in a code review.'),
        ('What is an oracle in code migration?',
         'The original program, running on the same inputs. Its outputs, records and abend codes are the expected result. Difftest compares the converted code with it case by case.'),
        ('Why not ask an AI to translate and then write unit tests?',
         'Tests written from the same reading of the code share its mistakes. Cases replayed against the original running program do not. Accepted difftest cases are afterwards exported as <code>.spptest</code> tests that no longer need the old system.'),
        ('Which parts are AI and which are deterministic?',
         'The compiler, the generated Java, the toolkit that parses COBOL, the gates and the comparison are deterministic. AI drafts sections of business code, and it passes the same compile, test and difftest gates as hand-written code.'),
        ('How do you test a COBOL migration?',
         'Run the original and the converted code on the same cases, compare outputs, records, COMMAREA bytes and database rows, classify every difference, and keep the accepted cases as regression tests.'),
    ]
    faq_body, faq_head = faq_section(faq_items)
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Conversion / AI migration</p><h1>AI migration needs an oracle.</h1>
<p class="lead">Legacy code migration using AI is fast at drafting and weak at judging. Can AI convert COBOL? It can draft, but only the original program, running, can tell you whether the draft behaves like the system it replaces.</p></div></section>

<section class="band"><div class="wrap"><p class="kicker">Reliability</p><h2>Can AI convert COBOL? Legacy code migration using AI, tested.</h2>
<p class="section-intro">Not by itself, and our own conversions show why. On the public AWS CardDemo, drafts from the specialised drafting model often adopted the right validation order and branches, but the final code needed correction by a lead: fixed-width amount rules, zero-interest journal entries and group accumulation in the posting and interest jobs. Some drafts were not usable. The draft for the account-update transaction mixed in Java, used the wrong state and area-code tables, and was rewritten. The drafts for the transaction-type maintenance and user-directory programs were also rewritten.</p>

<p>A draft that compiles is not a draft that behaves. On the paragraph-translation measure we track, about 74% compile first time with best-of-N and gates. That number says nothing about behaviour, which is why the gates go further than compilation.</p>

</div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">What breaks</p><h2>The places an unchecked conversion goes wrong.</h2>
<div class="table-wrap" role="region" aria-label="Where COBOL conversions break" tabindex="0"><table>
<thead><tr><th scope="col">Area</th><th scope="col">What the original actually does (public samples)</th></tr></thead>
<tbody>
<tr><th scope="row">Decimal arithmetic</th><td>A COMPUTE lands in an 11-digit field before the limit comparison. A banking sample does S9(10)V99 arithmetic without ON SIZE ERROR, so a debit of 0.01 on -9,999,999,999.99 wraps to 0.00 and is accepted. A 32,348 result is cut to 2,348 in an S9(4) COMP field.</td></tr>
<tr><th scope="row">State and control flow</th><td>At end of file, the interest job rewrites its loop marker, so the last account group is written but not carried forward. The daily report adds the last amount again on the EOF iteration. A menu program indexes its table with an invalid option after reporting it.</td></tr>
<tr><th scope="row">File and database I/O</th><td>A failed duplicate write still leaves the earlier balance change in place. Db2 host values with no indicator, VARCHAR padding, cursor limits and SQLCODE values all change visible results. Record layouts are fixed-length bytes.</td></tr>
<tr><th scope="row">CICS</th><td>COMMAREA contents, abend codes, RESP values and queue behaviour are part of the observable result, not just the screen text. Commands such as GET CONTAINER and WRITEQ NOSUSPEND needed converter work before they could be compared.</td></tr>
</tbody></table></div>

<p class="table-note">An LLM reading this code tends to normalise exactly these behaviours, or to fix them. The conversion has to reproduce them, or classify the departure on purpose.</p></div></section>

<section class="band"><div class="wrap"><p class="kicker">Difftest</p><h2>How the oracle catches errors.</h2>
<p class="section-intro">The original runs on the same synthetic cases as the converted code. For CardDemo the original COBOL runs under GnuCOBOL, and the Db2 programs run against PostgreSQL through an embedded-SQL precompiler. For GENAPP the original runs as Java generated by our conversion toolkit. The comparison covers outputs, records, COMMAREA, abend codes and database rows.</p>
<ul>
<li><strong>Differences are classified, not hidden.</strong> Each is intentional, a converter defect, approved, or an environment limit. In one case the original program crashes on an out-of-range menu index; the oracle copy guards it, and S++ returns an invalid-option result.</li>
<li><strong>The oracle is checked too.</strong> On GENAPP the comparison exposed two converter defects: a ten-digit number overflowing a nine-digit COMP field, and a numeric status compared with the text 00. Both were fixed so the oracle follows COBOL semantics.</li>
<li><strong>Early runs fail.</strong> The first round of the account-update transaction had three cases that differed on required diagnostics. Each was corrected one by one.</li>
</ul>

<p>Results on the two public samples: 3,558 CardDemo cases and 746 GENAPP operations with 0 differences, and 4,404 and 842 exported <code>.spptest</code> tests passing. Details: <a class="link-arrow" href="/performance/">test data</a>, <a class="link-arrow" href="/product/testing/">testing and debugging</a>.</p>

</div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">Division of labour</p><h2>COBOL to Java conversion using AI: what is deterministic, what is AI-assisted.</h2>
<div class="grid grid-2">
<div class="card"><h3>Deterministic</h3><ul><li>The toolkit parses each COBOL program; its structure becomes a rule card and an S++ skeleton.</li><li>The S++ compiler and generator produce the Java.</li><li>Compile, difftest and <code>.spptest</code> gates, and the classification of differences.</li></ul></div>
<div class="card"><h3>AI-assisted</h3><ul><li>Drafting the business code of one section at a time, after the interface has been fixed.</li><li>Your own agent or a specialised S++ drafting model can do it; the output passes the same gates.</li><li>Humans review business meaning.</li></ul></div>
</div>

<p class="table-note">The specialised model is being trialled as a drafter. Nothing is accepted on the model&rsquo;s word.</p></div></section>

<section class="band"><div class="wrap"><p class="kicker">Limits</p><h2>COBOL modernization with AI: what we do not claim.</h2>
<ul><li>The oracle is GnuCOBOL or toolkit-generated Java on Linux, not a z/OS system. EBCDIC bytes, real Db2 locking and CICS region scheduling are not covered by these results.</li>
<li>One date-validation module is checked against a compatibility shim, not against IBM Language Environment.</li>
<li>Three CardDemo IMS programs are delivered as specifications, not converted code.</li></ul>

<div class="btn-row"><a class="btn btn-dark" href="/conversion/">Conversion method</a><a class="btn btn-outline" href="/demos/">Live demos</a></div></div></section>
{faq_body}
{related('ai')}
{cta_band('Planning an AI-assisted migration?', 'Tell us the language, size and constraints, and we will explain how the oracle and gates would run on your own machines.')}'''
    return document('Legacy Code Migration Using AI: Why It Needs an Oracle | S++',
                    'Legacy code migration using AI: can AI convert COBOL? What breaks, how difftest against the running original catches it, and what stays deterministic in COBOL modernization.',
                    body, 'conversion', faq_head)


def cics_db2_migration():
    faq_items = [
        ('What does CICS to Java migration involve, and what happens to EXEC CICS commands in a CICS migration?',
         'Business decisions around the commands, such as validation, lookups and updates, become S++ code. The commands themselves are mapped to runtime calls by the conversion toolkit, and file, queue and database access is declared in APP files. COMMAREA layouts are kept at the technical boundary and compared byte for byte.'),
        ('Do I have to rewrite my BMS screens?',
         'S++ does not convert BMS maps. Screen navigation and SEND/RECEIVE MAP belong to the original runtime, and the converted transactions take plain request and response fields. In the public demos the transactions run headless or behind a small web front end.'),
        ('Is S++ a Db2 migration tool?',
         'It migrates the program logic that uses Db2, not the data. The SQL access of each converted program is re-declared in APP and PHY files for a JDBC database; moving the Db2 tables and their data is a separate job we do not claim to automate.'),
        ('Does S++ support Db2 to PostgreSQL migration?',
         'Partly, and we say exactly which part. The Db2 programs of the public CardDemo were verified against a PostgreSQL oracle, and the generated query binding is tested against PostgreSQL 16. We do not publish a Db2-to-PostgreSQL data migration feature or a certified database list; tell us your target.'),
        ('How do you verify CICS and Db2 behaviour?',
         'The original runs on the same cases and the results are compared: business response, COMMAREA and the database rows after each run. CardDemo and GENAPP show 0 differences over 3,558 cases and 746 operations.'),
        ('Is IMS supported?',
         'Not yet. IMS DL/I programs are delivered as rule specifications, as with three CardDemo programs.'),
    ]
    faq_body, faq_head = faq_section(faq_items)
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Conversion / CICS and Db2</p><h1>Move CICS transactions and Db2 access to a modern stack.</h1>
<p class="lead">CICS to Java migration with S++: in a CICS migration, business logic goes into S++, and the compiler generates the Java. Technical access to CICS resources and Db2 goes into APP and the platform. You do not rewrite the logic by hand, and you can compare the result with the original, transaction by transaction.</p></div></section>

<section class="band"><div class="wrap"><p class="kicker">Mapping</p><h2>CICS to Java migration: where each part of a CICS and Db2 program goes.</h2>
<div class="table-wrap" role="region" aria-label="CICS and Db2 mapping" tabindex="0"><table>
<thead><tr><th scope="col">In the COBOL program</th><th scope="col">In the converted system</th></tr></thead>
<tbody>
<tr><th scope="row">Validation, lookup order, calculations, outcomes</th><td>S++ scenarios and atomic services (SPP).</td></tr>
<tr><th scope="row">EXEC SQL: queries, cursors, locks, writes</th><td>Queries and writes generated from APP declarations; SQL codes are mapped, for example a missing parent row becomes the Db2 constraint code.</td></tr>
<tr><th scope="row">VSAM READ, WRITE, REWRITE, DELETE</th><td>Keyed repository operations in the same transaction as the SQL.</td></tr>
<tr><th scope="row">COMMAREA</th><td>A fixed-length layout bound by the APP adapter and compared in full.</td></tr>
<tr><th scope="row">SEND and RECEIVE MAP, BMS</th><td>Not converted. Transactions take plain request and response fields; message texts live in APP resource files.</td></tr>
<tr><th scope="row">Money movement</th><td>Quantum transfers, so conservation is checked by the runtime.</td></tr>
<tr><th scope="row">Rollback and abends</th><td>Transaction boundaries; a failed second write rolls back the first row.</td></tr>
</tbody></table></div>

<p class="table-note">The conversion toolkit maps common CICS commands (SEND, RESP/RESP2, TS and TD queues, GETMAIN, INQUIRE) and embedded SQL (cursors, WHENEVER, SQLCODE, commit) to runtime calls. IMS DL/I is not covered. <a class="link-arrow" href="/conversion/#toolkit">Toolkit details</a></p>

</div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">What the S++ looks like</p><h2>Rules in SPP, access in APP and PHY.</h2>
<div class="split"><div>{code(SNIPPET_ADMIN_MENU, 'SPP: CardDemo COADM01C (19 S++ lines, 288 COBOL lines)')}</div>
<div>{code(SNIPPET_PHY_JDBC, 'PHY: the demo repository on JDBC')}</div></div>

<p class="table-note">The same SPP runs unchanged when the PHY changes. See the <a class="link-arrow" href="/product/">language overview</a>.</p></div></section>

<section class="band"><div class="wrap"><p class="kicker">Worked examples</p><h2>CardDemo and GENAPP.</h2>
<div class="grid grid-2">
<div class="card"><h3>AWS CardDemo (Apache-2.0)</h3><p>A public credit-card sample with batch jobs, CICS online transactions and Db2. 44 programs converted: core batch jobs, CICS online flows, Db2 and IMS programs. Three Db2 programs (transaction-type browse and maintenance, and authorization fraud persistence) went through 108 cases and 354 program calls with 0 differences; for example the browse program is 2,098 COBOL lines and 382 S++ lines. 3,558 cases in all, 0 differences. <a class="link-arrow" href="/demos/#carddemo">Demo</a></p></div>
<div class="card"><h3>IBM GENAPP (EPL-2.0)</h3><p>A public insurance sample over CICS, Db2 and VSAM: 31 COBOL programs, 8,982 lines, 500 EXEC CICS statements and 56 EXEC SQL statements. Customers and motor, house, endowment and commercial policies are converted, with 746 compared operations and 0 differences. <a class="link-arrow" href="/demos/#genapp">Demo</a></p></div>
</div>

</div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">Verification</p><h2>CICS migration: how CICS and Db2 behaviour is checked.</h2>
<ul>
<li><strong>Db2 programs:</strong> the original SQL runs under GnuCOBOL with an embedded-SQL precompiler against PostgreSQL. The comparison covers the business response, the COMMAREA and the table contents afterwards.</li>
<li><strong>CICS programs:</strong> the toolkit is tried first on each online program. Where it stopped on a blocker, a GnuCOBOL fallback supplied the oracle. GENAPP ran on toolkit-generated Java.</li>
<li><strong>GENAPP observation points:</strong> the full 32,500-byte COMMAREA, the abend code, seven business tables and two VSAM mirror tables, with each case in its own database schema.</li>
<li><strong>Defects are reproduced, not fixed silently:</strong> for example a stale revision on a motor policy update leaves the Db2 row alone while the VSAM record is rewritten.</li>
</ul>

<p class="table-note">Not covered: BMS screens, production Db2 concurrency and locking, z/OS EBCDIC bytes and CICS region scheduling. IMS DL/I programs are specifications only. See <a class="link-arrow" href="/product/testing/">testing and difftest</a> and <a class="link-arrow" href="/performance/">test data</a>.</p>

</div></section>

<section class="band"><div class="wrap"><p class="kicker">Targets</p><h2>Db2 migration tool or not? Db2 to PostgreSQL migration and other target databases.</h2>
<p class="section-intro">Persistence is declared in APP and PHY, so the business code does not name a database. This is not a Db2 migration tool for tables and data; it re-declares each converted program&rsquo;s access. The demos run on H2. The generated query binding is also tested against PostgreSQL 16, and APP query providers can be plain JDBC, jOOQ, MyBatis or a non-SQL store. We have not published a certified database matrix; tell us the database you need. S++ Community, the Apache-2.0 compiler and runtime, is enough to run converted code in a single process; see <a class="link-arrow" href="/editions/">editions</a>.</p>

<div class="btn-row">{demo_buttons('/demo/genapp/', GENAPP_SOURCE, 'Try GENAPP', primary=False)}<a class="btn btn-dark" href="/conversion/">Conversion method</a></div></div></section>
{faq_body}
{related('cics')}
{cta_band('Have CICS and Db2 estates?', 'Tell us the programs, volumes and constraints. We will explain how verification would run on your own machines.')}'''
    return document('CICS to Java Migration and Db2 Access Without Rewriting Business Logic | S++',
                    'CICS to Java migration without a rewrite: CICS commands and Db2 SQL map to S++ code and APP access; what a Db2 migration tool and Db2 to PostgreSQL migration mean here. CardDemo and GENAPP examples.',
                    body, 'conversion', faq_head)



PAGES = {
    '/': home,
    '/product/': product,
    '/product/qservice/': qservice,
    '/product/testing/': testing,
    '/conversion/': conversion,
    '/demos/': demos,
    '/cobol-to-java/': cobol_to_java,
    '/ai-legacy-migration/': ai_legacy_migration,
    '/cics-db2-migration/': cics_db2_migration,
    '/investors/': investors,
    '/resources/': resources,
    '/performance/': performance,
    '/editions/': editions,
    '/credit-card/': credit_card,
    '/get-started/': get_started,
    '/contact/': contact,
    '/sdk/': sdk_index,
    '/releases/': releases_index,
    '/releases/26.12/': release_2612,
    '/reference/string-operators/': string_operators,
    '/reference/set-operators/': set_operators,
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
