"""Marketing and product pages of the public S++ website, plus the shared header and footer.

Content follows the maintainer's marketing source. Public-safety rules: no customer or bank names,
no legacy program identifiers; claims that are design targets are labelled as such.
"""
from pathlib import Path
import html
import json
import re
import sys

import markdown

BASE = Path(__file__).resolve().parent
BANK_CORE_DATA = BASE / 'static/bank-core'
CONFIG = json.loads((BASE / 'site_config.json').read_text())
SUPPORT_EMAIL = 'support@servpp.com'
SALES_EMAIL = 'sales@servpp.com'
INVESTORS_EMAIL = 'investors@servpp.com'
GITHUB_BASIC = 'https://github.com/lidonge/spp-basic'
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))
import demo_facts  # noqa: E402  one source of truth for the demo fact boxes

GITHUB_EXAMPLES = 'https://github.com/lidonge/spp-examples'
GITHUB_CREDIT_CARD = 'https://github.com/lidonge/spp-credit-card'
CC_SANDBOX = 'https://sandbox.servpp.com/swagger-ui/index.html'
PRIVACY_EMAIL = 'privacy@servpp.top'
BILLING_EMAIL = 'billing@servpp.top'
CARDDEMO_SOURCE = GITHUB_EXAMPLES + '/tree/main/demos/carddemo'
GENAPP_SOURCE = GITHUB_EXAMPLES + '/tree/main/demos/genapp'
EXCHANGE_SOURCE = GITHUB_EXAMPLES + '/tree/main/demos/opex-exchange'

NAV = [
    ('product', '/product/', 'Product'),
    ('conversion', '/conversion/', 'Conversion'),
    ('industries', '/industries/', 'Industries'),
    ('performance', '/performance/', 'Performance'),
    ('credit-card', '/credit-card/', 'Credit card'),
    ('demos', '/demos/', 'Live demos'),
    ('pricing', '/pricing/', 'Pricing'),
    ('resources', '/resources/', 'Docs'),
    ('get-started', '/get-started/', 'Get started'),
    ('partners', '/partners/', 'Partners'),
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
<div><h2>Explore</h2><ul><li><a href="/industries/">Industries</a></li><li><a href="/demos/">Live demos</a></li><li><a href="/videos/">Videos</a></li><li><a href="/resources/">Documentation</a></li><li><a href="/book/">The book</a></li><li><a href="/articles/">Articles</a></li><li><a href="/pricing/">Pricing</a></li><li><a href="/get-started/">Get started</a></li><li><a href="/contact/">Contact</a></li></ul></div>
<div><h2>Company</h2><ul><li><a href="/investors/">Investors</a></li><li><a href="/partners/">Partners</a></li><li><a href="{GITHUB_BASIC}">S++ Community (open source)</a></li><li><a href="{GITHUB_EXAMPLES}">Examples repository</a></li><li><a href="https://platform.servpp.top/login">ServPP Platform</a></li></ul></div>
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


VIDEOS = json.loads((BASE / 'videos.json').read_text())
VIDEO_INDEX = {item['id']: item for series in VIDEOS for item in series['items']}


def video_player(video_id, extra_class=''):
    """Self-hosted player: files live under /media/ on the server, not in git."""
    item = VIDEO_INDEX[video_id]
    cls = 'video-player' + (' video-short' if item['short'] else '') + extra_class
    return (f'<div class="{cls}"><video controls preload="none" playsinline poster="/media/{video_id}.jpg" '
            f'aria-label="{html.escape(item["title"], quote=True)}">'
            f'<source src="/media/{video_id}.mp4" type="video/mp4">'
            f'<track kind="captions" srclang="en" label="English" src="/media/{video_id}.vtt"></video></div>')


def video_section(kicker, heading, intro, ids, band=''):
    """One tasteful video block for a topic page, with a link to the full video library."""
    cards = ''.join(
        f'<figure class="video-card">{video_player(i)}<figcaption><strong>{html.escape(VIDEO_INDEX[i]["title"])}</strong>'
        f'<span>{html.escape(VIDEO_INDEX[i]["summary"])}</span></figcaption></figure>' for i in ids)
    return (f'<section class="band{band}"><div class="wrap"><p class="kicker">{kicker}</p><h2>{heading}</h2>'
            f'<p class="section-intro">{intro}</p><div class="video-row">{cards}</div>'
            f'<p class="video-more"><a class="link-arrow" href="/videos/">More videos</a></p></div></section>')


def videos():
    groups = ''
    for series in VIDEOS:
        cards = ''.join(
            f'<figure class="video-card{" video-card-short" if item["short"] else ""}">{video_player(item["id"])}'
            f'<figcaption><strong>{html.escape(item["title"])}</strong><span>{html.escape(item["summary"])}</span></figcaption></figure>'
            for item in series['items'])
        groups += (f'<section class="band"><div class="wrap"><h2>{html.escape(series["series"])}</h2>'
                   f'<p class="section-intro">{html.escape(series["blurb"])}</p><div class="video-row">{cards}</div></div></section>')
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Videos</p><h1>Watch S++ at work.</h1>
<p class="lead">Short films on the language, verified conversion, the ledger core and how we measure it. Every video has English captions. Narration uses a synthetic voice.</p>
<p class="table-note" style="color:inherit">Performance methods and hardware are documented on the <a href="/performance/">performance page</a>.</p></div></section>
{groups}
{cta_band()}'''
    return document('Videos | S++ (ServPP)', 'Watch S++ (ServPP) videos: the language, verified legacy conversion, the ledger core, QService, how we measure performance and configuration across deployment targets.', body, 'videos')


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
    gc = '<a href="/data/gc-deployment-advice.md">GC deployment advice</a>'
    def table(label, head, rows):
        body = ''.join('<tr><th scope="row">' + r[0] + '</th>' + ''.join(f'<td class="num">{c}</td>' for c in r[1:-1]) + f'<td>{r[-1]}</td></tr>' for r in rows)
        cols = ''.join(f'<th scope="col" class="num">{h}</th>' for h in head[1:-1])
        return (f'<div class="table-wrap" role="region" aria-label="{label}" tabindex="0"><table>'
                f'<thead><tr><th scope="col">{head[0]}</th>{cols}<th scope="col">{head[-1]}</th></tr></thead><tbody>{body}</tbody></table></div>')
    matching = table('Order matching performance on AWS c8a', ['Order matching', 'Throughput', 'Basis'], [
        [f'One market, one matcher thread, GC set as in the {gc}', '1.56 million orders/s', 'measured (median of 5 runs, spread 18%)'],
        ['Same, JVM default G1', '880,000 orders/s', 'measured (3 runs)'],
        ['End to end: remote clients, intake, matching, receipt', 'about 1.2 million orders/s', 'measured; clients on a second host in the same placement group'],
        ['2 independent markets in parallel, one matcher thread each', '3.2 million orders/s', 'measured (median of 3 runs); 32-vCPU host, see note'],
        ['4 independent markets in parallel', '5.7 million orders/s', 'measured (median of 3 runs); 32-vCPU host'],
        ['8 independent markets in parallel', '11.8 million orders/s', 'measured (median of 3 runs); 32-vCPU host'],
    ])
    transfers = table('Balance transfer performance on AWS c8a', ['Threads, each on its own accounts', 'Transfers per second', 'Basis'], [
        ['1 thread', 'about 68 million', 'measured (median of 3 runs, spread 5%)'],
        ['2 threads', 'about 117 million', 'measured (median of 3 runs)'],
        ['4 threads', 'about 235 million', 'measured (median of 3 runs)'],
        ['8 threads', 'about 474 million', 'measured (median of 3 runs)'],
        ['16 threads', 'about 908 million', 'measured (median of 3 runs)'],
        ['32 threads', 'about 1.69 billion', 'measured (median of 3 runs, spread 14%)'],
    ])
    return ('<h3>Order matching (QService, S++ Enterprise)</h3>'
            '<p>An exchange order book generated from S++: each incoming order is matched, and every fill and fee is settled as conserved transfers inside the same transaction.</p>'
            + matching +
            '<p class="table-note"><strong>Hardware:</strong> single-market and end-to-end rows: AWS c8a.2xlarge, AMD EPYC 9R45 (Zen 5), 8 vCPU dedicated, one thread per core, JDK 25 (Temurin), Linux; the end-to-end run uses six remote clients and six intake threads in the matcher&#39;s L3 cache group. '
            'Multi-market rows: AWS c8a.8xlarge, AMD EPYC 9R45 (Zen 5), 32 vCPU dedicated in four 8-core cache groups, JDK 25, each market in its own JVM with a 6 GB heap on two dedicated cores, GC as advised (one market on this host: 1.6 million orders/s). '
            'Throughput rises as more markets run in parallel. Cloud hosts, results vary by about &plusmn;20%. Fully generated code (SPP+APP+compiler), no hand-written server code. GC settings: ' + gc + '.</p>'
            '<h3>Balance transfers (S++ quantum transfers)</h3>'
            '<p>The basic conserved operation every S++ ledger is built on: one debit and one credit, applied together or not at all, so value is never created or lost.</p>'
            + transfers +
            '<p class="table-note"><strong>Hardware:</strong> AWS c8a.8xlarge, AMD EPYC 9R45 (Zen 5), 32 vCPU dedicated, one thread per core in four 8-core cache groups, JDK 25 (Temurin), one JVM. '
            'Throughput rises as more threads run in parallel; above 8 threads the run reaches into a second cache group and each added thread gains a little less. Cloud host, results vary by about &plusmn;20%. Fully generated code.</p>')


SNIPPET_QUERY = '''repository events
    where (account == account.id and seq > cursor.seq)
    first 50
    using ledger nextEvents;

persist balances insert keys (accountNumber, currencyCode) ...'''

SNIPPET_CARDDEMO = '''quantum update applyBillPayment(BillPaymentAccount, BillPaymentLeg, BillPaymentPlan) {
    billPaymentAccount.balance -> billPaymentLeg.clearing : billPaymentPlan.amount;
}'''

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


def banking_band():
    """Owner 12-13: banking promotion. Every claim links to measured evidence; hardware lines live on /performance/."""
    return '''<section class="band band-dark" id="core-banking"><div class="wrap"><p class="kicker">Core banking on QService</p>
<h2>A core banking system that keeps growing. Performance, accuracy and reliability stop being the bottleneck.</h2>
<p class="lead">Write the bank&#39;s rules once in S++. QService executes every money movement as a conserved transfer, and capacity grows without rewriting the core: reads and ordinary writes scale out, and the quantum core scales up on bigger machines.</p>
<div class="grid grid-3">
<article class="card"><h3>Reads scale out, the core scales up</h3><p>Reads and ordinary writes scale out with replicated databases. The quantum core scales up with cores on one machine: about 68 million balance transfers per second on one thread and about 1.69 billion on 32 threads; order matching from 1.6 to 11.8 million orders per second as independent markets go from 1 to 8. Measured on AWS c8a.8xlarge with AMD EPYC 9R45 (Zen 5) and 32 vCPUs, using fully generated code.</p><p><a class="link-arrow" href="/performance/">Measured numbers and hardware</a></p></article>
<article class="card"><h3>Accuracy by construction</h3><p>Money is never created or lost: every transfer debits and credits together or not at all, totals are checked at runtime and in every test, and retries return the first result instead of debiting twice.</p><p><a class="link-arrow" href="/product/qservice/">How conservation works</a></p></article>
<article class="card"><h3>Reliability without a single point of failure</h3><p>Every space is a replica holding all accounts; a divergent space is outvoted and corrected per transaction, and a new space joins from a running one while the rest keep serving. The same S++ gives identical results locally, distributed, or on QService.</p><p><a class="link-arrow" href="/product/qservice/">QService reliability</a></p></article>
</div>
<p class="table-note"><strong>Matching on AWS c8a.</strong> Generated S++ matching reached 1.56 million orders per second on one matcher thread on c8a.2xlarge and 11.8 million orders per second across eight independent markets on c8a.8xlarge. Both hosts used AMD EPYC 9R45 (Zen 5). <a href="/performance/#comparison">Benchmarks and exchange-wide reference points</a>.</p>
<p class="table-note">Nasdaq reports whole-exchange traffic. The S++ benchmarks measure matching and settlement.</p>
<ul class="table-note">
<li><strong>A record, not a limit.</strong> Nasdaq's figure is the busiest traffic it has published, not the most INET can handle. The record is not dated, and Nasdaq's systems have been upgraded since.</li>
<li><strong>The whole exchange, not the core.</strong> Nasdaq's number covers everything an order passes through: network gateways, the order-entry protocol, pre-trade risk checks, regulatory controls and routing, market-data feeds, sequencing, journaling and disaster-recovery copies. Ours measures the matching and settlement core only.</li>
<li><strong>Real markets, not a test load.</strong> Nasdaq handles thousands of securities with uneven, bursty traffic. Our benchmark sends synthetic orders spread evenly across 8 markets.</li>
<li><strong>Newer hardware.</strong> We measured on a current cloud processor. Nasdaq's record was set on the hardware of its day.</li>
</ul>
<p class="table-note">What the comparison does show: the matching and settlement core is not where an S++ exchange runs out of capacity.</p>
<div class="btn-row"><a class="btn btn-primary" href="/contact/">Talk to us about your core</a><a class="btn btn-secondary" href="/demos/">See the banking demos</a></div>
</div></section>'''


def cta_band(heading='Talk to us about your core systems.', text='Evaluate S++ on a real business flow, or ask how verifiable conversion would work for your legacy estate.', subject=None):
    subject = subject or 'Contact'
    href = f'mailto:{SALES_EMAIL}?subject=' + subject.replace(' ', '%20')
    return f'''<section class="band band-dark"><div class="wrap"><h2>{heading}</h2><p class="section-intro">{text}</p>
<div class="btn-row"><a class="btn btn-primary" href="{href}">Email {SALES_EMAIL}</a><a class="btn btn-secondary" href="/demos/">Try the live demos</a></div></section></div>'''.replace('</section></div>', '</div></section>')


PILOT_TERMS = 'Free for qualified enquiries: write from a company address and tell us the system and the language. We take at most 3 programs a month, first come first served, and we do not promise a delivery date. Your source is processed only in a private environment and never goes into a public repository.'


def pilot_band(page):
    return cta_band('Send us one program. We\u2019ll show you the comparison.',
                    'Pick a COBOL program you know well. We run it beside its S++ conversion on the same inputs and report every difference, with its reason. ' + PILOT_TERMS,
                    f'Parity pilot ({page})')


# ---------------------------------------------------------------- pages

def home():
    body = f'''
<section class="film" aria-label="S++ in under two minutes"><div class="film-frame"><video controls autoplay muted playsinline preload="auto" poster="/media/H2.jpg" aria-label="S++: what we build and sell (under two minutes)"><source src="/media/H2.mp4" type="video/mp4"><track kind="captions" srclang="en" label="English" src="/media/H2.vtt" default></video></div><p class="film-note">S++ in under two minutes: what we build and sell today. Starts muted; turn on sound in the player. Narration uses a synthetic voice. <a href="/videos/">More videos</a></p></section>
<section class="hero"><div class="wrap">
<div><p class="kicker">S++ &middot; ServPP</p>
<h1>572 lines of COBOL. 74 lines of S++. 0 differences.</h1>
<p class="lead">The bill-payment program from AWS&rsquo;s public CardDemo, converted to S++ and compared case by case with the original COBOL. All 44 programs: 3,558 cases, 0 differences. S++ keeps business rules short enough for people to review, and balances can only move by transfer.</p>
<div class="btn-row"><a class="btn btn-primary" href="/demo/carddemo/">Try CardDemo in your browser (no sign-in)</a><a class="btn btn-secondary" href="mailto:sales@servpp.com?subject=Parity%20pilot%20(home)">Send us one program to compare</a></div>
<p class="table-note" style="margin-top:14px">Counts are physical lines of the whole COBOL program against the S++ file with its rules; agreement covers the generated cases, not all inputs. <a class="link-arrow" href="/performance/">Method and evidence</a></p></div>
<div>{code(SNIPPET_CARDDEMO, 'From CardDemo COBIL00C.spp', 'The only line that moves money in the converted bill payment. A balance is never assigned, only transferred.')}</div>
</div></section>

<div class="strip"><div class="wrap"><ul><li>S++ Community: open source (Apache-2.0), full compiler</li><li>Write and run your own S++ for free</li><li>Legacy converted and compared case by case with the original</li></ul></div></div>

<section class="band"><div class="wrap"><p class="kicker">The problem</p><h2>Decades of core logic nobody can review.</h2>
<div class="split"><div><p class="section-intro">Banking and trading systems written in COBOL, C, RPG and Java scatter business logic across programs, stored procedures, middleware configuration and scripts. A single record <code>MOVE</code> becomes dozens of field-by-field lines. Every change ripples, review is manual, migration is risky, and the experts are retiring.</p></div>
<div><p class="section-intro">AI now writes more code than people can read. Without a language that keeps output short and structured, review becomes the bottleneck, and trust in the result erodes.</p></div></div></div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">Four pillars</p><h2>What S++ delivers.</h2>
<div class="grid grid-2">
<article class="card"><span class="num">01</span><h3>A readable business layer</h3><p>Business is written once in SPP: scenarios, atomic services, rules and quantum conservation. Redundancy is treated as a defect that the compiler reports. Storage, interfaces and deployment live in APP and PHY.</p><p><a class="link-arrow" href="/product/">The language</a></p></article>
<article class="card"><span class="num">02</span><h3>Conservation verified by machines</h3><p>Quantum conservation makes &ldquo;value is never created or lost&rdquo; a system guarantee that the compiler and runtime check on every transfer. Calculations run locally, queries run in parallel, and each scenario commits once. No two-phase commit, no cross-service locks.</p><p><a class="link-arrow" href="/product/">The language</a></p></article>
<article class="card"><span class="num">03</span><h3>QService performance</h3><p>QService runs generated order matching at <a href="#throughput">1.56 million orders per second</a> on one thread of an AWS c8a cloud host (JVM default settings: 880,000). The table gives its hardware line.</p><p><a class="link-arrow" href="/product/qservice/">QService</a></p></article>
<article class="card"><span class="num">04</span><h3>Verifiable legacy conversion</h3><p>The old system is the answer key. Every converted program is compared case by case with the original, differences are classified, and accepted comparisons become an independent S++ test suite. COBOL (with CICS, Db2 and JCL) is the proven path; RPG and C are assessed per codebase.</p><p><a class="link-arrow" href="/conversion/">The conversion method</a></p></article>
</div></div></section>

<section class="band" id="throughput"><div class="wrap"><p class="kicker">Measured</p><h2>Order matching and transfers, generated from S++.</h2>
<p class="section-intro">QService is a business-agnostic conservation executor, part of S++ Enterprise.</p>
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
<div class="card"><div class="stat">44 programs</div><p class="stat-label">AWS CardDemo, COBOL to S++: 44 programs converted. 3,558 test cases compared with the original, 0 differences.</p></div>
<div class="card"><div class="stat">31 programs</div><p class="stat-label">IBM GENAPP, COBOL with CICS and Db2 to S++: all 31 programs converted. 746 operations compared with the original, 0 differences.</p></div>
<div class="card"><div class="stat">373 of 401 endpoints</div><p class="stat-label">S++ Exchange (rebuilt from the open-source OPEX exchange): 93% of the business REST endpoints verified. 2,783 checkpoints compared with the original, 0 unexplained differences. The other 28 call services missing from the open-source code.</p></div>
</div><p class="table-note"><a class="link-arrow" href="/conversion/">Method, evidence table and the CardDemo case study</a></p></div></section>

<section class="band"><div class="wrap"><p class="kicker">Open source</p><h2>An open credit card platform, with S++ as the requirement.</h2>
<p class="section-intro">An issuer-side credit card platform mapped to BIAN 14.0, Apache-2.0, on S++ Community: 24 domain packages, 229 scenarios, 630 S++ tests passing on the native runtime, on Spring Boot with MyBatis and on TypeScript.</p>
<div class="btn-row"><a class="btn btn-dark" href="/credit-card/">Open credit card platform</a><a class="btn btn-outline" href="{CC_SANDBOX}">Try the live API sandbox</a><a class="btn btn-outline" href="/get-started/">Get started</a></div></div></section>

<section class="band band-dark"><div class="wrap"><p class="kicker">Live demos</p><h2>Try it yourself.</h2>
<div class="grid grid-3">
<div class="card" style="background:#13324f;border-color:#2c5273"><h3>AWS CardDemo, converted from COBOL to S++ {demo_badge()}</h3><p>The public AWS credit-card sample, converted program by program and runnable in your browser.</p><p><a class="link-arrow" href="/demos/#carddemo">Details</a></p></div>
<div class="card" style="background:#13324f;border-color:#2c5273"><h3>IBM GENAPP insurance sample, converted from COBOL to S++ {demo_badge()}</h3><p>The public IBM CICS insurance sample: customers and motor, endowment, house and commercial policies, runnable in your browser.</p><p><a class="link-arrow" href="/demos/#genapp">Details</a></p></div>
<div class="card" style="background:#13324f;border-color:#2c5273"><h3>A super exchange on your personal desktop {demo_badge()}</h3><p>A working exchange on one desktop machine, built on QService.</p><p><a class="link-arrow" href="/demos/#exchange">Details</a></p></div>
</div></div></section>

<section class="band"><div class="wrap"><div class="split">
<div id="pricing"><p class="kicker">Pricing</p><h2>Free to write and run your own S++.</h2><p>Writing your own S++ is free: write, compile, generate, test and run in production with no metering. S++ Community, the open-source edition, is complete for single-process applications and uses the same fully optimised compiler as S++ Enterprise; Enterprise adds distributed deployment and transaction coordination (built on open-source Seata and DTM).</p>
<h3>QService Disk edition</h3>
<p>For small and mid-sized businesses, Disk edition stores durable state in memory-mapped files across a primary space and a replica space. The space coordinator runs in the application. Each transaction is acknowledged after its data is flushed to disk, so throughput grows with the number of concurrent callers and latency depends on the disk; for lower latency use an SSD with power-loss protection.</p>
<ul>
<li><strong>Starter</strong> covers up to 1,000 transactions per second (TPS) for USD 199/month.</li>
<li><strong>Growth</strong> covers up to 5,000 TPS for USD 499/month.</li>
</ul>
<p>An annual subscription costs the same as ten monthly payments. Non-production use is free. Email support is included, with a reply by the next business day.</p>
<p>The license is based solely on sustained throughput, measured as average TPS over each minute. Bursts are allowed. Exceeding the limit only triggers a notification. QService never blocks or slows transactions because of the limit. Account and machine counts do not affect pricing.</p>
<p>To qualify, self-declare that your business has fewer than 250 employees and annual revenue of USD 50 million or less. For larger deployments or the in-memory multi-space edition, contact <a href="mailto:{SALES_EMAIL}">{SALES_EMAIL}</a>.</p>
<p>Platform registration is open; paid plans cannot be purchased yet. Conversion pilots are arranged by email today: <a href="mailto:sales@servpp.com?subject=Parity%20pilot%20(home)">sales@servpp.com</a>. Open-source tools and documentation remain available without registration.</p><div class="btn-row"><a class="btn btn-dark" href="/pricing/">See pricing and plans</a></div></div>
<div id="investors"><p class="kicker">Investors</p><h2>Business software for the AI era.</h2><p>S++ is a programming language for business rules, designed to make business logic easier to express, review, test and change across industries. AI can assist with drafting; people remain responsible for approval. Conservation and QService provide distinctive capabilities for systems that move value, while open-source adoption, enterprise software and modernization offer three paths to commercialization.</p><div class="btn-row"><a class="btn btn-outline" href="/investors/">Investor information</a></div></div>
</div></div></section>
{banking_band()}
{pilot_band('home')}
'''
    return document('S++ (ServPP): core systems that humans can review again',
                    'S++: business rules people can review; value moves only by transfer. COBOL conversions checked against the original: 3,558 cases, 0 differences.',
                    body)


def product():
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Product</p><h1>One concise business language. Technology underneath.</h1>
<p class="lead">S++ is made of three layers, a ledger-grade execution service called QService, and a test and debugging toolchain built around business language: code people can review, conservation machines verify, and measured throughput published with its hardware on the <a href="/performance/">performance page</a>.</p>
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
<p class="section-intro">Deploy as LOCAL (S++ Community), or distributed or as QService parallel spaces (S++ Enterprise), with the SPP unchanged. The same tests run on every deployment and must agree, and traces are comparable across deployments. Rules can be pushed down to QService, to the database (compiled to SQL), to stream processing, or to gateways.</p>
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
<p class="table-note">Both emit targets run in one process with LOCAL transactions on one database; a construct a target cannot express yet is a build error that names it. Distributed deployment is S++ Enterprise and is never a silent fallback. The open <a class="link-arrow" href="/credit-card/">credit card platform</a> compiles on all three targets and reports 630 passing test cases on each (native, Spring Boot with MyBatis, TypeScript), with 0 failed and 0 skipped.</p>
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
<p class="lead">QService is a business-agnostic conservation executor: atomic multi-leg conservation, key-ordered pools, hash-deployed prefabs, and an asynchronous command log for space-coordinator recovery. Generated order matching has been measured at <a href="#measured">1.56 million orders per second</a> on one matcher thread of an AWS c8a cloud host.</p>
<p>QService Disk edition is available to small and mid-sized businesses. <a href="/pricing/#qservice-disk">See Disk edition pricing</a>.</p></div></section>

<section class="band"><div class="wrap"><p class="kicker">Reliability</p><h2>Conservation as a system guarantee.</h2>
<p class="section-intro">Traditional ledgers choose between strong consistency (two-phase commit, long locks) and throughput (eventual consistency plus after-the-fact repair). Quantum conservation removes that choice.</p>
<div class="grid grid-2">
<div class="card"><h3>Money is never created or lost</h3><p>All legs of each commit conserve. Totals are checked at runtime and in every test.</p></div>
<div class="card"><h3>No double debit</h3><p>The request key lets a retry recover an existing result. Hosted vote-mode services evaluate balance-dependent amounts in each space during execution. Typed voting commands carry fixed transfer amounts.</p></div>
<div class="card"><h3>Deployment does not change semantics</h3><p>A local transaction (S++ Community), a distributed transaction and QService parallel spaces (S++ Enterprise) give identical results.</p></div>
<div class="card"><h3>Parallel-friendly</h3><p>Different accounts commit simultaneously, and every space applies commands in parallel. Conflicts on one account are handled locally.</p></div>
<div class="card"><h3>Two arbitration modes</h3><p>In vote mode the space coordinator waits for every live space to return or time out. With two spaces the first result wins, and the reply still waits for the other space. Divergent results are corrected per transaction. In primary-space mode for order books, the primary enters and matches orders. Followers apply its transfer groups. A replicated order-book group needs a receipt from at least one live, caught-up follower before it can report success. Without a receipt, the answer is in doubt. If the primary dies, the next space in a fixed successor order takes over, as decided by a pluggable liveness service.</p></div>
<div class="card"><h3>Joining and replacing spaces</h3><p>Every space holds a full copy of its ledger’s accounts. QService never partitions those accounts across space groups. Additional spaces increase redundancy. To increase write capacity, add a space on a bigger machine and let it join block by block. Once it is serving, remove the old space. The administrator signs both membership changes.</p></div>
</div></div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">Performance</p><h2>Many remote hops collapse into one commit.</h2>
<ol class="flow">
<li><strong>Local calculation and validation.</strong> The atomic calculations, checks and requires of a scenario run in one process. The classic &ldquo;validation service, calculation service, posting service&rdquo; chain becomes a single commit.</li>
<li><strong>Parallel queries.</strong> Queries are declarative and never inside loops, so the compiler issues all reads of a scenario in parallel.</li>
<li><strong>One message, one commit.</strong> All conservation moves of a scenario are packed into one atomic command to QService: no two-phase commit and no cross-service locks.</li>
<li><strong>Rule push-down.</strong> Fees and similar rules can execute inside QService next to the data.</li>
</ol></div></section>

<section class="band" id="measured"><div class="wrap"><p class="kicker">Measured throughput</p><h2>QService order matching, measured.</h2>
{metrics_table()}
<p class="table-note">Order-book matching generated from S++, with its method and limits: <a class="link-arrow" href="/performance/">Performance and test data</a>.</p></div></section>

<section class="band band-white" id="deployment"><div class="wrap"><p class="kicker">Deployment options</p><h2>Three tiers, one business model.</h2>
<p class="section-intro">The S++ source is the same in every tier; only the deployment changes.</p>
<div class="grid grid-3">
<div class="card"><h3>S++ Community with PostgreSQL</h3><p>One application process; transfers settle in the application database. Free and open source. The right start for most applications.</p></div>
<div class="card"><h3>QService memory mode</h3><p>Two spaces in separate failure domains are the minimum for fault tolerance; this tier recommends three machines, one space each, across availability zones where possible, so a copy remains while a failed space is replaced. Nothing is written to disk; no confirmed transaction is lost unless all spaces fail together.</p></div>
<div class="card"><h3>QService memory-mapped primary/follower &times;2</h3><p>Two machines, each writing a memory-mapped log. Every reply waits until the transaction is flushed on both, so even a simultaneous power loss on both machines loses no confirmed transaction, provided each disk honours its flushes (use drives with power-loss protection). Recommended for small and mid-size companies; throughput grows with concurrency as more transactions share each flush.</p></div>
</div>
<h3 id="space-coordinator">Space coordinator deployment</h3>
<div class="grid grid-2">
<div class="card"><h3>Dedicated to one application</h3><p>Run the space coordinator in the application process (T1) or as a sidecar alongside it (T2).</p></div>
<div class="card"><h3>Shared gateway</h3><p>Run one standalone space coordinator to give several low-volume applications access to one remote space group. Each application gets its own token and namespace allowlist. Retries, receipt queries and linked reversals are scoped to the application ID, namespace and request key.</p></div>
</div>
<p class="table-note">Remote spaces identify the space coordinator with mutual TLS and enforce its namespace grant. See the <a class="link-arrow" href="/releases/26.12/#26-12-2">26.12.2 upgrade notes</a>.</p>
<p class="table-note">Details and Kubernetes guidance: <a class="link-arrow" href="/book/part-04-consistency-and-execution/20-quantum-execution/">Chapter 20</a> of the book.</p></div></section>

<section class="band"><div class="wrap"><p class="kicker">See it</p><h2>Run it on one desktop.</h2><p class="section-intro">The S++ Exchange demo (rebuilt from the open-source OPEX exchange) runs a working exchange on QService on a single desktop machine. The business layer is open source: <a href="https://github.com/lidonge/spp-exchange">spp-exchange</a> (Apache-2.0).</p><div class="btn-row"><a class="btn btn-dark" href="/demos/#exchange">Exchange demo</a><a class="btn btn-outline" href="/product/">Back to product</a></div></div></section>
{video_section('Video', 'The ledger core, explained.', 'Follow the ledger core from conserved transfers to QService deployment and recovery.', ['LC1', 'LC2'], ' band-white')}
{banking_band()}
{cta_band()}'''
    return document('QService | S++ (ServPP)', 'QService is a business-agnostic conservation executor with generated order matching measured at 1.56 million orders per second on one thread of an AWS c8a cloud host, with no two-phase commit.', body, 'product')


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
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Conversion</p><h1>Modernise COBOL without guessing what it did.</h1>
<p class="lead">We run the original program and the S++ conversion on the same inputs and compare every output: records, files, screen bytes, return codes. Every accepted case becomes an S++ test, so you can retire the old system and keep the tests. Your source never leaves your machines.</p>
<p class="table-note" style="color:inherit">AWS CardDemo: 44 programs, 3,558 cases, 0 differences &middot; IBM GENAPP: 31 programs, 746 operations, 0 differences &middot; agreement on generated cases, not all inputs. We keep the original&rsquo;s quirks first, so the comparison stays exact, then you decide each fix explicitly.</p>
<div class="btn-row"><a class="btn btn-primary" href="mailto:sales@servpp.com?subject=Parity%20pilot%20(conversion)">Send one program for a parity pilot</a><a class="btn btn-secondary" href="{CARDDEMO_SOURCE}">Read the CardDemo report and source</a></div>
<p class="table-note" style="color:inherit">COBOL (with CICS, Db2 and JCL) is the proven path; RPG and C are assessed per codebase.</p></div></section>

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
<tr><th scope="row">S++ Exchange (rebuilt from the open-source OPEX exchange)</th><td>Kotlin / JVM</td><td>Release 26.12: 93.0% of the business REST endpoints (373 of 401) verified directly against the original; 2,783 replay checkpoints in 82 runs, 0 unexplained differences. The 28 remaining endpoints proxy to services absent from the open-source tree.</td></tr>
<tr><th scope="row">AWS CardDemo (public sample, Apache-2.0)</th><td>COBOL (batch, CICS online, Db2)</td><td>44 programs converted; 3,558 difftest cases with 0 differences; 4,404 exported <code>.spptest</code> tests pass on S++.</td></tr>
<tr><th scope="row">IBM GENAPP insurance sample</th><td>COBOL (CICS, Db2)</td><td>All 31 programs converted; 746 compared operations (714 cases and four 8-step lifecycles) with 0 differences; 842 exported <code>.spptest</code> tests pass on S++. <a href="/demos/#genapp">Live demo</a>.</td></tr>
</tbody></table></div>
<p class="table-note">The business layer is open source: <a href="https://github.com/lidonge/spp-exchange">spp-exchange</a> (Apache-2.0).</p>
<p class="table-note">Per-program counts, the performance tables, methodology and downloadable data: <a class="link-arrow" href="/performance/">Performance and test data</a>.</p></div></section>

<section class="band" id="carddemo"><div class="wrap"><p class="kicker">Case study</p><h2>AWS CardDemo, converted from COBOL to S++.</h2>
<div class="split"><div><p>CardDemo is a public credit-card sample from AWS (Apache-2.0) with batch jobs, CICS online transactions and Db2 data. We converted every program that can be converted, then compared each against the COBOL original on 3,558 difftest cases. There were 0 differences. All cases were then replayed as <code>.spptest</code> tests on S++, so the converted system can be maintained without the COBOL.</p>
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
{video_section('Video', 'The original program as the answer key.', 'Two short films on verified conversion: each compares an original open-source program with its S++ rewrite.', ['KEY-02', 'KEY-04'], ' band-white')}
{pilot_band('conversion')}'''
    return document('Legacy conversion | S++ (ServPP)', 'Verifiable conversion of COBOL, C, RPG and Java to S++: the old system is the answer key. Evidence, method and the AWS CardDemo case study.', body, 'conversion')


def demo_facts_section():
    """Every demo at a glance: the shared fact box from demos/facts.json."""
    data = demo_facts.load()
    walkthroughs = {'bank-deposit', 'eshop', 'formance', 'ofbiz-bom'}
    items = ''
    for name in sorted(data['demos']):
        d = data['demos'][name]
        title = html.escape(d['title'])
        walkthrough = (f' &middot; <a class="link-arrow" href="/demos/{name}/" '
                       f'aria-label="Walkthrough for {title}">Walkthrough</a>'
                       if name in walkthroughs else '')
        items += (f'<div class="facts-item" id="facts-{name}"><h3>{title}</h3>'
                  f'{demo_facts.box_html(name, data)}'
                  f'<p><a class="link-arrow" href="{GITHUB_EXAMPLES}/tree/main/demos/{name}">Source and evidence</a>{walkthrough}</p></div>')
    return (f'<section class="band band-white" id="facts"><div class="wrap"><p class="kicker">S++ at a glance</p>'
            '<h2>Every demo: lines, evidence, performance, deployment.</h2>'
            '<p class="section-intro">The same box heads every demo README. Lines are counted by one layout-neutral rule on both sides, '
            'legacy against S++ only. Throughput is published only for numbers measured on a final build on AWS c8a, with the hardware line.</p>'
            f'{items}</div></section>')


def demos():
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Live demos</p><h1>Three real systems, converted and running. No sign-in.</h1>
<p class="lead">AWS CardDemo (44 COBOL programs) and IBM GENAPP (31 programs) converted to S++ and compared with the originals: 0 differences on 3,558 and 746 compared operations. Plus an exchange rebuilt from open-source OPEX, 93.0% of its business endpoints verified against the original.</p></div></section>

<section class="band" id="carddemo"><div class="wrap"><p class="kicker">Demo 1 {demo_badge()}</p><h2>AWS CardDemo converted from COBOL to S++: try it.</h2>
<div class="split"><div><p>The public AWS CardDemo credit-card sample (Apache-2.0): 44 programs converted (core batch jobs, CICS online flows with Db2 access, the IMS authorization flows and IMS batch utilities). 3,558 difftest cases against the COBOL original show 0 differences, and the exported native <code>.spptest</code> suites (4,404 tests) pass on S++.</p>
<p>30,175 COBOL lines became 3,976 S++ lines (physical lines of the whole COBOL programs against the S++ files holding their rules; adapters not counted).</p>
<p>Read the converted source alongside the original behaviour, and see what a concise, reviewable business layer looks like for a real card-management application.</p>
<div class="btn-row">{demo_buttons('/demo/carddemo/', CARDDEMO_SOURCE, 'Try CardDemo')}<a class="btn btn-outline" href="/demos/carddemo/">Read the CardDemo walkthrough</a></div></div>
<div class="card"><h3>What you can check</h3><ul><li>Customer, account, card and transaction flows</li><li>Batch and online behaviour in one system</li><li>Business rules written once, in SPP</li><li>The difftest and <code>.spptest</code> evidence</li></ul><p style="margin-top:12px"><a class="link-arrow" href="/conversion/#carddemo">Case study</a></p></div></div></div></section>

<section class="band band-white" id="genapp"><div class="wrap"><p class="kicker">Demo 2 {demo_badge()}</p><h2>IBM GENAPP insurance sample converted from COBOL to S++: try it.</h2>
<div class="split"><div><p>The public IBM CICS General Insurance Application (GENAPP, EPL-2.0): customer and policy transactions over CICS, Db2 and VSAM. All 31 programs are converted. 714 independent cases and four 8-step lifecycles, 746 operations in all, were compared with the COBOL original and show 0 differences.</p>
<p>8,982 COBOL lines became 923 S++ lines (physical lines, same counting).</p>
<p>Add a customer, then add, inquire, update and delete motor, endowment, house and commercial policies. The Source tab shows the original COBOL beside the S++, and a summary counts COBOL lines against S++ business lines, with APP and PHY binding counted separately.</p>
<div class="btn-row">{demo_buttons('/demo/genapp/', GENAPP_SOURCE, 'Try GENAPP')}<a class="btn btn-outline" href="/demos/genapp/">Read the GENAPP walkthrough</a></div></div>
<div class="card"><h3>What you can check</h3><ul><li>Customer and four kinds of insurance policy</li><li>Add, inquire, update and delete in one system</li><li>COBOL and S++ side by side, program by program</li><li>The comparison results, in the repository</li></ul></div></div></div></section>

<section class="band" id="exchange"><div class="wrap"><p class="kicker">Demo 3 {demo_badge()}</p><h2>A super exchange on your personal desktop</h2>
<div class="split"><div><p>A working exchange, built on QService, runs on one desktop machine. It is S++ Exchange (rebuilt from the open-source OPEX exchange, Kotlin/JVM), release 26.12: 93.0% of the business REST endpoints (373 of 401) are verified directly against the original; the 28 remaining endpoints proxy to services absent from the open-source tree. The business layer is open source: <a href="https://github.com/lidonge/spp-exchange">spp-exchange</a> (Apache-2.0).</p>
<p>Generated order matching has been measured at 1.56 million orders per second on one matcher thread of an AWS c8a cloud host (see the <a class="link-arrow" href="/product/qservice/#measured">measured numbers</a> and their hardware line).</p>
<div class="btn-row">{demo_buttons('/demo/exchange/', EXCHANGE_SOURCE, 'Try the exchange')}<a class="btn btn-outline" href="/demos/exchange/">Read the exchange walkthrough</a></div></div>
<div class="card"><h3>Why it matters</h3><ul><li>Matching, wallets and settlement on one machine</li><li>Business rules readable in S++</li><li>Conservation checked on every trade</li><li>The same SPP runs on QService, with a full ledger copy in each space</li></ul></div></div></div></section>

<section class="band"><div class="wrap"><h2>Run the examples locally</h2>
<p class="section-intro">Run the Petstore checkout and bank deposit examples, or trace an issuer-side credit card through the platform's lifecycle test.</p>
<div class="btn-row"><a class="btn btn-outline" href="/demos/petstore/">Petstore walkthrough</a><a class="btn btn-outline" href="/demos/bank-deposit/">Bank deposit walkthrough</a><a class="btn btn-outline" href="/demos/credit-card/">Credit card platform walkthrough</a></div>
<p><a class="link-arrow" href="/examples/">Examples</a> &middot; <a class="link-arrow" href="/sources/">Browse demo source</a></p></div></section>

<section class="band band-white"><div class="wrap"><h2>Bank-core capability demonstration</h2>
<p class="section-intro">Explore a bank core built with S++ on the Ledger Core and mapped to BIAN Service Landscape 14.0.</p>
<div class="btn-row"><a class="btn btn-outline" href="/bank-core/">Bank-core showcase</a><a class="btn btn-outline" href="/product/qservice/">Explore the Ledger Core</a><a class="btn btn-outline" href="mailto:{SALES_EMAIL}?subject=Ledger%20Core">Contact sales</a></div></div></section>

{demo_facts_section()}
<section class="band"><div class="wrap"><h2>How the COBOL demos were converted</h2>
<p class="section-intro">Both COBOL demos come from <a class="link-arrow" href="/cics-db2-migration/">CICS to Java migration</a> work. The <a class="link-arrow" href="/cobol-to-java/">COBOL to Java conversion</a> page describes the method.</p></div></section>
{pilot_band('demos')}'''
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
<ul><li><strong>Build new systems with S++ Community.</strong> Open-source tooling, examples and planned AI-agent guidance lower the barrier to experimentation. Our goal is sustained developer adoption and independently built applications.</li><li><strong>Scale with S++ Enterprise.</strong> Commercial capabilities include distributed deployment and transaction coordination (built on open-source Seata and DTM). <a href="/product/qservice/">QService</a>, the high-performance conservation engine, is part of S++ Enterprise. Enterprise licensing is a path to revenue where these capabilities meet customer needs.</li><li><strong>Modernize existing systems.</strong> Conversion and differential testing offer a practical entry point for organizations with established business logic. Migration services are one commercial opportunity, not the definition of S++.</li></ul>
<p>These paths share one language and ecosystem. They describe our commercialization strategy, not a claim of existing customer revenue or contracted demand.</p>

<h2>Evidence today</h2>
<p>Published examples span subscription billing, lending, ledgers, manufacturing bills of materials and digital-asset exchange. The public demonstrations and book show how business rules are expressed and composed. Conversion evidence illustrates comparisons against existing implementations within the tested scope; matching test results do not establish complete behavioral equivalence.</p>
<p>QService demonstrates a specialized execution capability for conserved transactions. Published measurements show <a href="/#throughput">1.56 million orders per second</a> of generated order matching on one thread of an AWS c8a cloud host. See the <a href="/product/qservice/#measured">measurement table and hardware configuration</a> for the workload and context. This is not a throughput claim for arbitrary business applications.</p>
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


PERF_HARDWARE = "AWS c8a.2xlarge, AMD EPYC 9R45 (Zen 5), 8 vCPU dedicated, one thread per core, JDK 25 (Temurin), Linux; numbers from fully generated code (SPP+APP+compiler), no hand-written server code."


def perf_table(caption, head, rows, label):
    cells = ''.join('<th scope="col"' + (' class="num"' if i else '') + '>' + h + '</th>' for i, h in enumerate(head))
    body = ''.join('<tr><th scope="row">' + r[0] + '</th>' + ''.join(f'<td class="num">{c}</td>' for c in r[1:]) + '</tr>' for r in rows)
    return (f'<div class="table-wrap" role="region" aria-label="{label}" tabindex="0"><table><thead><tr>{cells}</tr></thead>'
            f'<tbody>{body}</tbody></table></div><p class="table-note">{caption}</p>')


LADDER_SECTION = '''<section class="band band-white" id="cpu-ladder"><div class="wrap"><p class="kicker">Estimated, not measured</p><h2>What other server CPUs would do: a single-thread ladder.</h2>
<p class="section-intro">Only the first row was measured. The other rows scale that measurement by each CPU&rsquo;s published single-thread benchmark score relative to the AWS c8a host. They are labelled estimates.</p>
<div class="table-wrap" role="region" aria-label="Estimated matcher performance on other CPUs, estimated, not measured" tabindex="0"><table>
<thead><tr><th scope="col">CPU</th><th scope="col" class="num">Single-thread ratio vs c8a</th><th scope="col" class="num">Order matching, one thread, GC as advised</th></tr></thead>
<tbody>
<tr><th scope="row">AWS c8a, AMD EPYC 9R45 (Zen 5): <strong>measured</strong></th><td class="num">1.00</td><td class="num">1.56 million orders/s</td></tr>
<tr><th scope="row">Intel Xeon 8592+: estimated</th><td class="num">0.63</td><td class="num">about 980,000 orders/s</td></tr>
<tr><th scope="row">AMD EPYC 9654: estimated</th><td class="num">0.75</td><td class="num">about 1.17 million orders/s</td></tr>
<tr><th scope="row">AMD EPYC 9375F: estimated</th><td class="num">0.98</td><td class="num">about 1.52 million orders/s</td></tr>
<tr><th scope="row">AMD Ryzen 9 9950X: estimated</th><td class="num">1.23</td><td class="num">about 1.91 million orders/s</td></tr>
</tbody></table></div>
<p class="table-note"><strong>Estimated, not measured; uncertain by about &plusmn;30%.</strong> Method: 1.56 million orders/s (measured) times the CPU&rsquo;s PassMark single-thread score divided by the EPYC 9R45 score (3,812); ratios and results are rounded down. PassMark single-thread scores: EPYC 9R45 3,812; EPYC 9375F 3,762; EPYC 9654 2,876; Xeon Platinum 8592+ 2,411; Ryzen 9 9950X 4,726 (read 2026-12-13). Memory, cache and core count are not modelled. Measured row hardware: AWS c8a.2xlarge, AMD EPYC 9R45 (Zen 5), 8 vCPU dedicated, one thread per core, JDK 25 (Temurin), Linux; fully generated code (SPP+APP+compiler). Scores: <a href="https://www.cpubenchmark.net/singleThread.html">PassMark single-thread ratings</a>.</p>
</div></section>
'''

def performance():
    diff = perf_table(
        'Differential tests compare the S++ conversion with the original system on the same inputs. '
        'Counts come from the evidence files published below; each file lists every program or suite.',
        ['System', 'Original language', 'Compared', 'Differences', 'Exported .spptest tests'],
        [
            ('AWS CardDemo (public sample)', 'COBOL: batch, CICS online, Db2', '3,558 cases, 44 programs', '0', '4,404 pass, 0 fail, 0 skipped'),
            ('IBM CICS GENAPP (public sample)', 'COBOL: CICS, Db2', '746 operations: 714 cases plus four 8-step lifecycles; 31 programs converted', '0', '842 pass, 0 fail, 0 skipped'),
            ('S++ Exchange (rebuilt from the open-source OPEX exchange)', 'Kotlin / JVM, PostgreSQL', '2,783 checkpoints in 82 runs (release 26.12)', '0 unexplained; 55 classified departures (2,728 exact)', 'not exported'),
        ], 'Differential test results')
    parity = perf_table(
        'Tests passing, with 0 differences against the native run. &ldquo;Native&rdquo; is the S++ Community runtime. The Petstore counts differ per runtime because each runtime&rsquo;s suite has its own test set; they are not meant to be equal. The Native column was measured on the full CardDemo suite (146 files, 4,404 tests), all of which is in the public demo in this repo, all passing (tools/run-spptest.sh, Basic 26.12). The Spring Boot and TypeScript columns were last measured on the earlier 3,823-test suite (126 files) and have not been re-run. The credit card platform row counts test cases (62 test files) and was measured with the current suite in every column except Spring Boot with PostgreSQL (earlier suite) on S++ Basic main, 0 failed and 0 skipped. GENAPP&rsquo;s generated project uses no database tables, so the PostgreSQL run verifies datasource wiring, not DB-backed logic.',
        ['Demo', 'Native', 'Spring Boot, H2', 'Spring Boot, PostgreSQL', 'TypeScript'],
        [
            ('AWS CardDemo', '4,404', '3,823', '3,823', '3,823'),
            ('IBM GENAPP', '842', '842', '842', '842'),
            ('Bank deposit', '90', '90', '90', '90'),
            ('Petstore', '42 (+1 skipped)', '68', '68', '28'),
            ('Credit card platform', '630', '630', '291 (earlier suite)', '630'),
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
        dl('README.md', 'what each file is'),
        dl('gc-deployment-advice.md', 'JVM garbage collector settings behind the matching figures'),
        dl('verification/carddemo-programs.csv', 'CardDemo cases and tests per program'),
        dl('verification/genapp-programs.csv', 'GENAPP operations per program and lifecycle'),
        dl('verification/opex-checkpoints.csv', 'S++ Exchange checkpoints per suite'),
        dl('verification/opex-coverage-summary.json', 'the S++ Exchange coverage figure and checkpoint totals'),
        dl('verification/oss-slices.csv', 'open-source slices: upstream, licence, pinned commit, scope, counts'),
        dl('verification/oss/fineract-difftest-summary.txt', 'runner output for each slice (eleven files, same folder)'),
        dl('NOTICE-third-party.md', 'upstream projects, licences, pinned commits'),
    ])
    body = f"""
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Evidence</p><h1>Performance and test data.</h1>
<p class="lead">What we measured, what we compared against the original systems, how, and what is not covered. Raw files are published for download.</p></div></section>

<section class="band"><div class="wrap">
<div class="notice"><p><strong>Single-market in-process benchmark hardware:</strong> {PERF_HARDWARE} Cloud host, results vary by about &plusmn;20%. The balance-transfer and independent-market rows were measured on AWS c8a.8xlarge (32 vCPU), see the table note. Figures marked estimated are not measured on this host and say how they were derived.</p></div>
<ul class="toc-list" style="margin-top:24px"><li><a href="#performance">Performance</a></li><li><a href="#cpu-ladder">CPU ladder (estimated)</a></li><li><a href="#comparison">Reading the comparison</a></li><li><a href="#limits">Known limits</a></li><li><a href="#correctness">Correctness data</a></li><li><a href="#method">Methodology</a></li><li><a href="#downloads">Downloads</a></li></ul>
</div></section>

<section class="band band-white" id="performance"><div class="wrap"><p class="kicker">Performance</p><h2>An exchange order book, generated from S++.</h2>
<p class="section-intro">The workload is the matching core of S++ Exchange: one market, 1 million orders. The business code is read-only S++ (not edited for speed), the APP file selects representations, and the compiler generates the services that QService hosts. Every optimisation is an explicit, documented APP key listed in the <a class="link-arrow" href="https://github.com/lidonge/spp-basic/blob/main/docs/reference/app-performance-keys.md">APP performance keys reference</a>; the business S++ was not edited. The business layer is open source: <a href="https://github.com/lidonge/spp-exchange">spp-exchange</a> (Apache-2.0).</p>
{metrics_table()}
<p class="table-note">The GC figures depend on the JVM settings: with the settings in the <a href="/data/gc-deployment-advice.md">GC deployment advice</a> matching is about 1.8 times faster than with the JVM default.</p>
</div></section>

{LADDER_SECTION}

<section class="band" id="comparison"><div class="wrap"><p class="kicker">Comparison</p><h2>Reading the comparison with bank cores and Nasdaq.</h2>
<p class="section-intro">The balance-transfer figures above measure the conservation core itself: one debit and one credit applied together in memory. Published bank-core figures count something different: whole business transactions, including database persistence. The two kinds of figure are not interchangeable.</p>
<p>The core measurement shows how much work the in-memory transfer path can do on this hardware. Whole-transaction throughput also depends on database commits, networking and application work. Measure those together to identify the bottleneck for a deployment.</p>
<div class="table-wrap" role="region" aria-label="Published reference points" tabindex="0"><table>
<thead><tr><th scope="col">Published reference point</th><th scope="col" class="num">Published figure</th><th scope="col">What it counts</th></tr></thead><tbody>
<tr><th scope="row"><a href="https://cdn.prod.website-files.com/6371f3e94a645947f33e2581/690a235a490f76b0c1457801_brochure_performance_27102025_v1.pdf">Thought Machine Vault Core</a></th><td class="num">8,000 per second, sustained</td><td>Whole banking transactions for a 70-million-account bank, as published by the vendor.</td></tr>
<tr><th scope="row"><a href="https://www.oracle.com/docs/tech/infosys-finacle-wr-osc.pdf">Infosys Finacle on Oracle</a></th><td class="num">50,000 per second, average</td><td>Whole banking transactions with database persistence, as published by the vendors.</td></tr>
<tr><th scope="row"><a href="https://www.nasdaqtrader.com/snippets/inet2.html">Nasdaq</a></th><td class="num">about 1.13 million messages per second</td><td>A record listed on the Nasdaq page, across the whole market (thousands of symbols). An observed record, not a ceiling; the same page says the platform handles more than one million messages per second.</td></tr>
</tbody></table></div>
<p>The bank figures describe separate workloads and test environments. The S++ rows report generated matching and settlement for a single market or for independent markets. The Nasdaq record covers exchange-wide messages.</p>
<p class="table-note">Whole bank transactions with PostgreSQL persistence: to be measured and published in the next patch release.</p>
</div></section>

<section class="band" id="limits"><div class="wrap"><p class="kicker">Known limits</p><h2>What these numbers do not show.</h2>
<ul>
<li><strong>Matcher figures are one thread, in process.</strong> The matching rows exclude the network, voting and replication. The end-to-end row includes remote clients and intake, still on one server.</li>
<li><strong>Cache placement.</strong> In the remote-client benchmark, placing ingress lanes in the matcher thread&rsquo;s L3 group improved completed throughput. A larger cache per core group or a shared last-level cache could help. That effect still needs a measurement.</li>
<li><strong>Cloud noise.</strong> Results on a cloud host vary by about &plusmn;20%; the tuned-GC matching figure varied by 18% between runs.</li>
<li><strong>Estimates are estimates.</strong> Rows marked estimated come from a measurement on other hardware scaled by a published benchmark ladder, not from a run on the stated CPU.</li>
<li><strong>One workload.</strong> All figures use the same single-market order trace. Other businesses will differ.</li>
</ul></div></section>

<section class="band band-white" id="deployment-modes"><div class="wrap"><p class="kicker">Deployment modes</p><h2>The same S++, six topologies, faults injected.</h2>
<p class="section-intro">The Petstore example (three applications, money and stock through a central ledger) ran unchanged in one process (S++ Community) and in five multi-process topologies (S++ Enterprise): Docker Compose with the native transaction coordinator and with DTM, Kubernetes (kind with generated Helm charts, faults from Chaos Mesh) with both transaction coordinators, and across two hosts. Each run drove 40 customer journeys with deterministic request keys while killing, pausing, partitioning or slowing applications, databases and the transaction coordinator; the client resent with the same key on <code>503</code>. Afterwards the stores were read directly: money and stock sums are zero, no position is negative, and every customer wallet is exact. Across 56 runs (2,135 journeys) there was no wallet mismatch, and every topology matched the single-process result. Not yet covered: QService topologies and a Petstore TCC topology; a process killed between stages with the native transaction coordinator relies on in-process compensation, so DTM is recommended for multi-process production.</p>
<p class="table-note">These are correctness runs on multi-core Linux hosts, not throughput measurements.</p></div></section>
<section class="band" id="correctness"><div class="wrap"><p class="kicker">Correctness data</p><h2>The original system is the answer key.</h2>
{diff}
<h3 style="margin-top:36px">Test parity across runtimes</h3>
{parity}
<h3 style="margin-top:36px">S++ Exchange: checkpoints and coverage</h3>
<p>Release 26.12 (tag <code>opex2spp-26.12</code>, 2026-12-09) re-ran every suite on one tree: 82 runs give 2,783 checkpoints, replayed against the pinned original (<a class="link-arrow" href="https://github.com/opexdev/core">opexdev/core</a>, MIT) over a PostgreSQL 16 oracle. 2,728 are exact, 55 are classified departures, and none differs unexplained. The per-suite counts of this release are in <a href="/data/verification/opex-checkpoints.csv"><code>opex-checkpoints.csv</code></a>. The 55 classified departures, by suite: core trading 3 (a rejected-row record differs for fill-or-kill, market GTC and unsupported constraints); wallet consumers 2 (the oracle harness has no transaction proxy); wallet admin leftovers 6 (the original fails with a database error when two or more deposit statuses are given); fee configuration 1 (missing-row insert in the original); accountant activity 3 (the original cache ignores the reporting currency); blockchain gateway admin 10 (defects of the source); pair settings 4 (order types rendered in canonical form, and a duplicate-insert crash); live order reads 4; market REST 1 (null-pointer crash in the original when no status is given); profile pf2 4 and profile pf2 API 3 (page-request crashes in the original, answered as validation errors); price management API 2 (the S++ margin is declared with 10 digits, 6 of them fractional, and keeps six); market pair list 2 (the original keeps 18 fraction digits; the accepted S++ type keeps 12); wallet snapshot statistics 5 (two snapshot rows on the same day); on-chain localization API 4 (2 setup rows that the original cannot insert, and 2 surrogate-id gaps after a conflicting re-save; row content is identical); gateway API 1 (the original rejects the update body before the controller runs). The full-stack Docker Compose comparison was not part of this run and remains open. The 2026-12-07 run, before this release, had 1,930 checkpoints in 45 suites (1,885 exact, 45 classified).</p>
<div class="grid grid-3" style="margin-top:20px">
<div class="card"><div class="stat">93.0%</div><p class="stat-label">of the business REST endpoints are verified directly against the original: 373 of 401 (release 26.12); counting REST endpoints, Kafka handlers and jobs together, 396 of 424 (93.4%)</p></div>
<div class="card"><div class="stat">476</div><p class="stat-label">REST endpoints in the original; 75 judged technical and replaced by open-source components, leaving a denominator of 401</p></div>
<div class="card"><div class="stat">2,783</div><p class="stat-label">replay checkpoints in 82 runs: 2,728 exact, 55 classified, 0 differ</p></div>
</div>
<p class="table-note">An endpoint counts as verified only when its business logic was replayed against the original at that endpoint. The mapping from endpoint to checkpoint set is a judgement, not a machine proof, and the translation is not complete: 28 REST endpoints are not translated (configuration, content and user-level endpoints, support endpoints and the landing external-rate endpoint). Their handlers proxy to opex-config, opex-support and opex-storage, which are absent from the pinned open-source tree, and the route <code>/v1/rate/{{base}}/EXTERNAL</code> has no backend there either. This is the only S++ Exchange coverage figure we publish, with the all-handlers figure of the same release.</p>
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
<li>S++ Exchange covers 373 of 401 business REST endpoints (see coverage above) and its full-stack Compose comparison is still open.</li>
<li>Performance numbers are single-server and on one workload; see the limits above.</li>
</ul>
<p class="table-note">The converted S++ and oracle drivers for the open-source slices and the S++ Exchange translation workspace are not yet public. CardDemo, GENAPP and the S++ Exchange demo are in the <a href="{GITHUB_EXAMPLES}">public examples repository</a>, with per-case reports and commands to re-run them.</p>
</div></section>

<section class="band" id="downloads"><div class="wrap"><p class="kicker">Downloads</p><h2>Raw data and summaries.</h2>
<p class="section-intro">MIT-licensed, except where <code>NOTICE-third-party.md</code> says otherwise. We do not publish the order trace used as the workload , customer material, or the source of the S++ Enterprise modules (QService and distributed deployment).</p>
<ul class="toc-list" style="display:block">{downloads}</ul>
<p class="table-note">CardDemo, GENAPP and S++ Exchange per-case evidence files are in the examples repository: <a href="{CARDDEMO_SOURCE}">CardDemo</a>, <a href="{GENAPP_SOURCE}">GENAPP</a>, <a href="{EXCHANGE_SOURCE}">S++ Exchange demo</a>.</p>
</div></section>
{video_section('Video', 'How we measure it.', 'A short film on how we measure generated S++ services and QService. The figures, hardware and measurement basis are documented on this page.', ['BENCH-L'], ' band-white')}
{cta_band('Want to see a measurement run?', 'Evaluators can ask us to run or witness any of these tests on their own workload.')}"""
    return document('Performance and test data | S++ (ServPP)', 'Performance of S++ generated services (measured and estimated figures, labelled), differential test counts against the original COBOL, Java, Kotlin and other systems, methodology and downloadable data.', body, 'performance')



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
<p class="lead">S++ Community is the open-source edition: the full compiler, the single-process runtime, the tools and the public extension interfaces. S++ Enterprise is the commercial edition: everything in Community plus distributed deployment and transaction coordination (built on open-source Seata and DTM). <a href="/product/qservice/">QService</a>, the high-performance conservation engine, is part of S++ Enterprise. Both editions share the same reviewable language and the same machine-checked conservation.</p></div></section>

<section class="band"><div class="wrap"><p class="kicker">Comparison</p><h2>What each edition contains.</h2>
{editions_table()}
<p class="table-note"><strong>Plans and editions:</strong> S++ Community is free and open source (single process). Memberships (PLUS, PRO, ULTRA and TEAM) cover AI conversion, AI-assisted development, Enterprise edition builds, hosted services and tools; ULTRA and TEAM add cloud containers. QService is part of S++ Enterprise. For licensing, contact <a class="link-arrow" href="mailto:{SALES_EMAIL}">{SALES_EMAIL}</a>. Enterprise suites such as distributed deployment and transaction coordinators build on open-source components (Seata, DTM). <a class="link-arrow" href="/pricing/">Pricing</a></p>
</div></section>

<section class="band band-white"><div class="wrap"><div class="grid grid-2">
<div class="card"><h3>S++ Community</h3><p>Write, compile, generate, test and run your own S++ in production with no metering and no account. One process can host several application domains and settle quanta in the same process. The generator is the one Enterprise uses, with every optimisation turned on. Formerly called the basic SDK; the source is at <a class="link-arrow" href="{GITHUB_BASIC}">github.com/lidonge/spp-basic</a> (to be renamed spp-community, with the old address redirecting).</p></div>
<div class="card"><h3>S++ Enterprise</h3><p>Enterprise provides multi-process routing, deployment generation and distributed transaction engines built on open-source Seata and DTM. For distributed quantum execution, use <a class="link-arrow" href="/product/qservice/">QService</a> in memory mode or Disk edition. Use TCC when each domain must keep its own database. The business SPP does not change when you move from Community to Enterprise. <a class="link-arrow" href="mailto:{SALES_EMAIL}">{SALES_EMAIL}</a></p></div>
</div></div></section>

<section class="band"><div class="wrap"><p class="kicker">Versions</p><h2>One release train, calendar versions.</h2>
<p class="section-intro">Both editions share one version number in the form YY.MM.patch, for example 26.12.1. Patch releases can include fixes and deployment updates. The December release of each year is a long-term support (LTS) release. Each feature release also has a codename, a bright star in alphabetical order; the first is <strong>S++ 26.12 &ldquo;Altair&rdquo;</strong>. The language specification is versioned separately as S++ Language 1.x, and each release states the language version it implements: 26.12 implements S++ Language 1.0, the first versioned language release. Enterprise support for an LTS release lasts 24 months.</p>
<div class="btn-row"><a class="btn btn-dark" href="/releases/26.12/">Release notes: S++ 26.12</a><a class="btn btn-outline" href="/pricing/">Pricing</a></div></div></section>
{cta_band('Need distributed deployment or QService?', 'Tell us about your workload and topology, and we will explain what S++ Enterprise adds.')}'''
    return document('Editions: S++ Community and S++ Enterprise | S++ (ServPP)', 'S++ Community is the open-source edition with the full compiler and the single-process runtime; S++ Enterprise adds distributed deployment and transaction coordination (built on open-source Seata and DTM); QService, the conservation engine, is part of S++ Enterprise.', body, 'product')


def release_status():
    """One switch: site_config.json key release_2612_date. null = Upcoming; an ISO date (YYYY-MM-DD) = Released on that date."""
    date = CONFIG.get('release_2612_date')
    if date:
        return True, date
    return False, None


def patch_2612_1():
    """Section for the 26.12.1 patch release; empty until site_config.json sets release_2612_1_date."""
    date = CONFIG.get('release_2612_1_date')
    if not date:
        return ''
    return f'''<section class="band band-white" id="26-12-1"><div class="wrap"><p class="kicker">Patch release &middot; <span class="badge badge-live">Released {date}</span></p><h2>26.12.1: fixes.</h2>
<p class="section-intro">26.12.1 is the first patch release of 26.12 &ldquo;Altair&rdquo;. It contains fixes and no new language features.</p>
<h3>QService (S++ Enterprise)</h3>
<ul>
<li><strong>Vote mode: bounds that differ between binding registries.</strong> If two binding registries address the same physical position with different limits, for example several space coordinators sharing one space group, a later transfer with a looser limit could publish ahead of an undecided one, in an order that is not a legal serial order. Such transfers now wait for each other. This affects only deployments in which two registries define the same position; hosted vote was not affected.</li>
<li><strong>Vote mode: committed value outside the shared bounds.</strong> Transfers on the same position may overlap only while the committed value is inside the shared bounds; otherwise they wait. This affects the same deployments as the previous item.</li>
<li><strong>Hosted bound collections.</strong> A collection that APP binds to an implementation class with <code>bind X.f implementation</code> is now stored in that class on the hosted path. In 26.12.0 the binding was accepted and ignored there, and the default ring was used. If the class cannot be used on the hosted path, the build fails with <code>PUSH_COLLECTION_BINDING_UNSUPPORTED</code>. This affects applications that bind such a collection on a hosted unit.</li>
<li><strong>License soft limit.</strong> QService reads a signed license file that carries a transaction-rate limit and an expiry date. Going over the limit or past the expiry only logs, shows in the status JSON and the Prometheus gauges, and sends a report; nothing is ever blocked. Without a valid license QService runs in an evaluation state and logs a warning. The <code>qservice.license.*</code> keys are documented in the QService runtime keys reference.</li>
<li><strong>Tests.</strong> New tests cover vote serializability for empty cycles and for a vetoed funding credit.</li>
</ul>
<h3>S++ Community</h3>
<ul>
<li><strong>Hosted generator and bound collections.</strong> The compiler fix for the item above. The generated hosted unit now names the collection binding. The APP keys <code>hosted.atomic.typedTransfers</code> and <code>hosted.atomic.coalesceCredits</code> are now documented keys rather than experimental ones.</li>
</ul>
<h3>S++ Enterprise modules</h3>
<ul><li>No code changes since 26.12.0. The 26.12.1 tag marks the same code, so that all components share one version number.</li></ul>
<h3>Demos and book</h3>
<ul>
<li><strong>Demos.</strong> The bank-deposit and petstore demos no longer intercept quantum services, so they build on S++ Community without <code>allowQuantumIntercept</code>. Their tests use a single-caller harness, the demo APP files no longer use <code>concurrency: snapshot</code> (the version column is the default concurrency check), and the petstore APP uses <code>readCache</code> on its Person, Goods and Product tables.</li>
<li><strong>Book.</strong> Appendix I now describes hosted collection bindings. Chapter 20 states that vote-mode amounts are fixed deltas or per-space evaluation, and that the compiler checks the conserved group only. Chapters 38 and 39 and the exchange demo guide state that the public exchange demo runs in memory mode and does not recover after a restart.</li>
</ul>
</div></section>'''


def patch_2612_5():
    date = CONFIG.get('release_2612_5_date')
    if not date:
        return ''
    return f'''<section class="band band-white" id="26-12-5"><div class="wrap"><p class="kicker">Patch release &middot; <span class="badge badge-live">Released {date}</span></p><h2>26.12.5: S++ Community fixes</h2>
<p class="section-intro">A bug-fix release of S++ Community. It has one behaviour change and one upgrade note.</p>
<ul>
<li><strong>Behaviour change: bounds for pick and graph-path debits.</strong> A quantum update that debits a position reached through a pick or a longer graph path, such as <code>desk.slot.pieces</code>, now needs an entry in the call's <code>bounds</code> block, like any other debit. A missing bound is the compile error <code>SPP_QUANTUM_BOUND_REQUIRED</code>. Add the bound, or write <code>[null, null]</code> if the debit has no limit.</li>
<li><strong>Typed runtime enforcement.</strong> Graph-path bounds are enforced at runtime; an overdraft through a bounded graph path is rejected and nothing moves.</li>
<li><strong>Quantum settlement.</strong> Limits are intersected across aliased call-site paths, a retried JDBC settlement is replayed by request fingerprint, reversals are checked against the original limits, and a transfer between two names for the same position is rejected.</li>
<li><strong>PostgreSQL upgrade note.</strong> The JDBC quantum journal gains two nullable columns. Apply the one-statement migration before starting the new version; see <code>docs/quantum-journal-postgresql-upgrade.md</code> in the repository.</li>
<li><strong>TypeScript target.</strong> Composite keys, several repositories on one datasource, stored scalar arrays and picks inside loops now generate correctly. A general statement in a quantum update is reported as unsupported on the <code>ts-nest</code> and <code>spring-mybatis</code> targets.</li>
</ul>
<p class="table-note"><a class="link-arrow" href="{GITHUB_BASIC}/releases/tag/26.12.5">Release page</a></p>
</div></section>'''


def patch_2612_2():
    date = CONFIG.get('release_2612_2_date')
    if not date:
        return ''
    return f'''<section class="band band-white" id="26-12-2"><div class="wrap"><p class="kicker">Patch release &middot; <span class="badge badge-live">Released {date}</span></p><h2>26.12.2 &mdash; QService shared gateway</h2>
<p class="section-intro">The second Altair patch lets several low-volume applications share one space coordinator and access a single remote space group.</p>
<ul>
<li><strong>Per-application access.</strong> Configure application IDs, bearer tokens and namespace allowlists with <code>qservice.boundary.apps</code>. The HTTPS endpoint can also require client certificates. The gateway scopes retries, receipt queries and linked reversals to the application ID, namespace and request key. Applications permitted in the same namespace can share its accounts.</li>
<li><strong>Remote namespace admission.</strong> Each remote space identifies the space coordinator with mutual TLS and checks the namespace against the current membership table. A restricted space coordinator must supply an authorized namespace on business commands.</li>
<li><strong>Upgrade.</strong> SpaceWire v7 requires upgrading the space coordinator and its remote spaces together. Use the standalone launcher with a fresh, empty group. An existing group requires restored registries and the same application IDs.</li>
<li><strong>Book.</strong> Chapter 20 describes both dedicated space coordinators and the shared gateway.</li>
</ul>
<p class="table-note"><a class="link-arrow" href="/articles/whats-new-26-12-2/">What&rsquo;s new in 26.12.2</a> &middot; <a class="link-arrow" href="/product/qservice/#space-coordinator">QService deployment options</a></p>
</div></section>'''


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

{patch_2612_5()}
{patch_2612_2()}
{patch_2612_1()}

<section class="band"><div class="wrap"><p class="kicker">Editions</p><h2>Two editions, one release.</h2>
<p class="section-intro">26.12 is the first release with the two edition names: <strong>S++ Community</strong> (open source, formerly called the basic SDK) and <strong>S++ Enterprise</strong> (commercial). The Enterprise edition provides distributed deployment and transaction coordination. Distributed quantum execution uses QService in memory mode or Disk edition, or TCC when each domain must keep its own database. The compiler stays whole and fully optimised in Community.</p>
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
<li><strong>All logic generated from S++.</strong> The Community runtime no longer has a generic interpreting layer: every check, calculation, update and transfer of an application is generated code from its S++ source, with no fallback path.</li>
<li><strong>Mixed transaction blocks in Community.</strong> One transaction can combine quantum transfers, ordinary database updates (AT) and saga steps in one process. The compiler generates the compensation for each stage; there is no two-phase commit across databases. See <a class="link-arrow" href="/book/part-04-consistency-and-execution/19-transactions/">Chapter 19</a>.</li>
<li><strong>Extension points for the TypeScript target.</strong> Two public extension points, off by default, let an Enterprise module plug a quantum store into the <code>ts-nest</code> target. Community output is unchanged.</li>
<li><strong>Deployment review fixes.</strong> A superseded space coordinator is now fenced and its in-flight calls end as unknown; only live, caught-up followers count toward a success reply; a transaction whose effects cannot be captured now fails instead of replying success.</li>
</ul>
<p class="table-note">Details: <a class="link-arrow" href="/sdk/user-guide/">SDK user guide</a> &middot; <a class="link-arrow" href="/sdk/technical-services/">Technical services</a></p></div></section>

<section class="band"><div class="wrap"><p class="kicker">QService (S++ Enterprise)</p><h2>Reliability and a new deployment mode.</h2>
<ul>
<li><strong>Primary/follower for order books.</strong> Followers apply the transfer groups shipped by the primary and never match orders themselves. A success reply needs at least one follower that is live and caught up to hold the round; otherwise the answer is <em>in doubt</em> and the caller retries with the same request key. On takeover, the successor seals the old generation from the most advanced verified copy, and a confirmed round is never left out.</li>
<li><strong>Vote mode: safe when spaces disagree.</strong> A majority per transaction can no longer combine into a set of transactions that no space could legally apply. When spaces disagree, the reply waits for the correction, and a transaction whose corrected final state would break a bound is rejected. Transactions on which all spaces agree pay nothing extra. A space coordinator that is fenced, because it was declared dead or replaced, is refused on every operation that changes a space; its open transactions can only end as unknown and are settled from the spaces&rsquo; evidence.</li>
<li><strong>New deployment mode: memory-mapped primary/follower &times;2.</strong> Two machines each write a memory-mapped log, and every transaction is answered only after the flush that covers it has completed on both (group commit, 1 ms batch window by default). Even a simultaneous power loss on both machines loses no confirmed transaction, provided each disk honours its flushes (use drives with power-loss protection). Recommended for small and mid-size companies; throughput grows with concurrency as more transactions share each flush. See <a class="link-arrow" href="/product/qservice/#deployment">Deployment options</a>.</li>
<li><strong>TypeScript applications on QService.</strong> A NestJS application generated with <code>--target ts-nest</code> can settle through QService via a Java space-coordinator sidecar on the same host (loopback TLS 1.3). This release supports one application and memory-mode spaces.</li>
</ul>
<p class="table-note">How it works: <a class="link-arrow" href="/book/part-04-consistency-and-execution/20-quantum-execution/">Chapter 20</a> of the book.</p></div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">Upgrade notes</p><h2>Upgrade the primary and its followers together.</h2>
<ul>
<li>QService recovery images and probes use a new format (QSR v4), and the space protocol (SpaceWire) has new messages. Upgrade the primary and all followers, and every space coordinator with its spaces, at the same time; mixing versions is not supported.</li>
<li>The memory-mapped mode only replies after the flush. There is no asynchronous flush option.</li>
<li>Kubernetes: guidance for running spaces as a StatefulSet is in Chapter 20; a packaged chart is not part of this release.</li>
</ul></div></section>

<section class="band"><div class="wrap"><p class="kicker">Versioning</p><h2>How releases are named.</h2>
<ul>
<li>Version numbers are YY.MM.patch and shared by the compiler, both runtimes, the Enterprise modules and the website. Artifacts and tags use numbers only, for example 26.12.0 and 26.12.1.</li>
<li>Patch releases contain fixes only and keep the codename.</li>
<li>The .12 release each year is LTS. Enterprise LTS support: 24 months. Other releases are supported until the next release.</li>
<li>Codenames are bright stars in alphabetical order: Altair, then Bellatrix, Capella and so on.</li>
<li>The language specification is versioned separately as S++ Language 1.x; the release notes state which version a release implements. 26.12 implements <strong>S++ Language 1.0</strong>, the first versioned language release.</li>
</ul></div></section>
{cta_band('Questions about 26.12?', 'Write to us about the editions, upgrades or support.')}'''
    title = 'S++ 26.12 "Altair" release notes' + (f' (released {date})' if released else ' (upcoming)') + ' | S++ (ServPP)'
    desc = ('Release notes' if released else 'Upcoming release notes') + ' for S++ 26.12 "Altair", the first LTS release: S++ Community and S++ Enterprise editions, the new text operators, all logic generated from S++, mixed transaction blocks in Community, QService primary/follower and vote-mode reliability, the memory-mapped primary/follower deployment mode and TypeScript on QService.'
    return document(title, desc, body, 'resources')


def releases_index():
    released, date = release_status()
    badge = f'<span class="badge badge-live">Released {date}</span>' if released else '<span class="badge">Upcoming</span>'
    patch_rows = ''
    for patch in (5, 2, 1):
        patch_date = CONFIG.get(f'release_2612_{patch}_date')
        if patch_date:
            patch_rows += f'<tr><th scope="row"><a class="link-arrow" href="/releases/26.12/#26-12-{patch}">26.12.{patch}</a></th><td>Altair (patch)</td><td><span class="badge badge-live">Released {patch_date}</span></td></tr>'
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Releases</p><h1>S++ releases.</h1>
<p class="lead">Versions are YY.MM.patch and shared by both editions. Each feature release has a star codename; the December release is LTS.</p></div></section>
<section class="band"><div class="wrap"><div class="table-wrap" role="region" aria-label="Releases" tabindex="0"><table>
<thead><tr><th scope="col">Version</th><th scope="col">Codename</th><th scope="col">Status</th></tr></thead>
<tbody>{patch_rows}<tr><th scope="row"><a class="link-arrow" href="/releases/26.12/">26.12</a></th><td>Altair (LTS)</td><td>{badge}</td></tr></tbody></table></div>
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

<section class="band band-white"><div class="wrap"><h2>Install</h2>
<p>Put JDK 25 or newer on your PATH. On macOS or Linux, install the CLI from the latest S++ Community release.</p>
<pre><code>curl -fsSLO {GITHUB_BASIC}/releases/latest/download/install.sh &amp;&amp; sh install.sh &amp;&amp; export PATH="$HOME/.local/bin:$PATH"</code></pre>
<p>For VS Code, <a href="{GITHUB_BASIC}/releases/latest/download/spp-tools-basic-0.1.5.vsix">download the VSIX</a> and choose <strong>Extensions → Install from VSIX</strong>.</p></div></section>

<section class="band"><div class="wrap"><h2>Build from source</h2><div class="grid grid-3">
<article class="card"><span class="num">01</span><h3>Install JDK 25</h3><p>The S++ toolchain and the generated code run on JDK 25 (Temurin or any JDK 25 distribution).</p></article>
<article class="card"><span class="num">02</span><h3>Get S++ Community</h3><p>Clone the source from GitHub and follow its README to build the CLI. The repository keeps the name spp-basic until the planned rename to spp-community.</p><p><a class="btn btn-dark" href="{GITHUB_BASIC}">S++ Community on GitHub</a></p></article>
<article class="card"><span class="num">03</span><h3>Try the examples</h3><p>The examples repository holds Petstore, bank deposit, CardDemo, GENAPP and the exchange demo, each with source and tests.</p><p><a class="btn btn-outline" href="{GITHUB_EXAMPLES}">Examples on GitHub</a></p></article>
</div></div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">Platform</p><h2>Sign in from the command line or the editor.</h2>
<p class="section-intro">The ServPP platform at <a href="https://platform.servpp.top">platform.servpp.top</a> issues SDK sign-in through a device flow: the CLI or editor plugin shows a short code, you open the platform in your browser, check that the code matches and approve the device. Memberships and credit packs are managed there; see <a href="/pricing/">Pricing</a>. S++ Community itself does not need a platform account.</p>
<div class="btn-row"><a class="btn btn-dark" href="https://platform.servpp.top/login">Open the platform</a><a class="btn btn-outline" href="/pricing/">Pricing</a><a class="btn btn-outline" href="/editions/">Community and Enterprise</a></div></div></section>

<section class="band"><div class="wrap"><p class="kicker">Learn</p><h2>Cheat sheet, book and manuals.</h2>
<div class="grid grid-3">
<article class="card"><h3>Cheat sheet</h3><p>The compact language reference in the Guide, with the text, set and filter operator references.</p><p><a class="link-arrow" href="/guide/">Guide</a> &middot; <a class="link-arrow" href="/reference/string-operators/">String operators</a> &middot; <a class="link-arrow" href="/reference/set-operators/">Set and filter operators</a></p></article>
<article class="card"><h3>The book</h3><p>The English book on business modelling, language mechanisms and engineering practice.</p><p><a class="link-arrow" href="/book/">Read the book</a></p></article>
<article class="card"><h3>Tutorial and SDK manuals</h3><p>A first scenario, then the user guide and technical services.</p><p><a class="link-arrow" href="/tutorial/">Tutorial</a> &middot; <a class="link-arrow" href="/sdk/">SDK manuals</a></p></article>
</div></div></section>
{video_section('Video', 'A first lesson, in under a minute.', 'The first short lesson of the SEVEN LINES series: entity facts, technical identity and versioning in S++.', ['SL01'], ' band-white')}
{cta_band('Need help getting started?', 'Write to us and we will point you to the right material.')}'''
    return document('Get started | S++ (ServPP)', 'Install S++ Community with JDK 25, build from source, or explore the guide, book and SDK manuals.', body, 'get-started')


def partner_terms():
    source = Path(__file__).resolve().parent / 'partners' / 'terms.md'
    content = markdown.markdown(source.read_text(encoding='utf-8'), extensions=['tables'])
    content = content.replace('<table>', '<div class="table-wrap"><table>').replace('</table>', '</table></div>')
    body = f'<div class="policy-content"><article class="book-article"><p><a href="/partners/">Partner program</a></p>{content}</article></div>'
    return document('Partner agreement | S++ (ServPP)', 'The S++ Partner Agreement: tiers, referral fee and resale margin, no exclusivity, confidentiality and termination, in plain English.', body, 'partners', '<link rel="stylesheet" href="/book.css">')


def partners():
    rows = [
        ('Entry', 'Accept the <a href="/partners/terms/">partner agreement</a>, name one contact', 'One pilot delivered, two people trained', 'Several delivered projects, joint reference'),
        ('S++ Community, book, demo kits', 'Yes', 'Yes', 'Yes'),
        ('Referral fee: 10% of first-year collected revenue, one-time', 'Yes', 'Yes', 'Yes'),
        ('Resale margin on Enterprise and QService (first year; renewals 10%)', '&ndash;', '20%', '25%'),
        ('White-label AI conversion (priced 20% below list)', '&ndash;', 'Yes', 'Yes'),
        ('Support', 'Email', 'Partner-priority email', 'Named contact and escalation'),
        ('Listing on the ServPP partner page', 'Optional', 'Yes', 'Yes, with case study'),
    ]
    trs = ''.join(f'<tr><th scope="row">{a}</th><td>{b}</td><td>{c}</td><td>{d}</td></tr>' for a, b, c, d in rows)
    table = ('<div class="table-wrap" role="region" aria-label="Partner tiers" tabindex="0"><table>'
             '<thead><tr><th scope="col">Benefit</th><th scope="col">Registered</th><th scope="col">Certified</th><th scope="col">Strategic</th></tr></thead>'
             f'<tbody>{trs}</tbody></table></div>')
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Partners</p><h1>The S++ Partner Program.</h1>
<p class="lead">For firms that build or modernise core systems and want to offer S++ and verifiable legacy conversion to their clients. You do not need to be large: one named person who can run the demos and one pilot project are enough to start.</p></div></section>

<section class="band"><div class="wrap"><p class="kicker">Who it is for</p><h2>Integrators, consultancies and independent developers.</h2>
<div class="grid grid-2">
<div class="card"><h3>System integrators and implementation firms</h3><p>Firms that build or modernise core systems for banks, insurers, payment and fintech companies, loyalty and billing platforms. Mainframe-modernisation boutiques are a natural fit.</p></div>
<div class="card"><h3>Consultancies and independent developers</h3><p>Advisers to organisations that still run COBOL or RPG and want to see their business logic converted and checked against the original.</p></div>
</div></div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">What partners get</p><h2>Six things.</h2>
<div class="grid grid-3">
<div class="card"><h3>S++ Community, free</h3><p>Open source (Apache-2.0): the full compiler and single-process runtime, with no account and no metering, including production use. <a class="link-arrow" href="{GITHUB_BASIC}">Source</a></p></div>
<div class="card"><h3>Training material</h3><p>The <a class="link-arrow" href="/book/">online book</a>, the language cheat sheet, the <a class="link-arrow" href="/resources/">documentation</a> and a partner onboarding session for your first project.</p></div>
<div class="card"><h3>Demo kits</h3><p>Ready-to-run public demos by industry, with the exact commands, so you can show a client something real in 15 minutes. <a class="link-arrow" href="/demos/">Live demos</a></p></div>
<div class="card"><h3>Resale of Enterprise and QService</h3><p>S++ Enterprise adds distributed deployment with transaction coordinators (built on open-source Seata and DTM). QService is licensed by sustained throughput. Partners earn a resale margin on licences they sell and support. <a class="link-arrow" href="/editions/">Editions</a></p></div>
<div class="card"><h3>White-label AI conversion</h3><p>Offer COBOL or Java to S++ conversion under your own name, using the ServPP conversion service and toolkit. The original program is run as the answer key and a comparison report is delivered with every result. <a class="link-arrow" href="/conversion/">Conversion</a></p></div>
<div class="card"><h3>A technical support path</h3><p>A named ServPP contact, partner-priority email support, and escalation for conversion and deployment questions.</p></div>
</div></div></section>

<section class="band"><div class="wrap"><p class="kicker">Evidence you can show a client</p><h2>Public, and live in a browser.</h2>
<ul>
<li>AWS CardDemo (COBOL, CICS, Db2, IMS): 44 programs converted, 3,558 differential cases, 0 differences against the original COBOL.</li>
<li>IBM GENAPP (COBOL, CICS, Db2, VSAM): 31 programs, 746 compared operations, 0 differences against the original COBOL.</li>
</ul>
<p class="table-note">Agreement is on the generated cases, not on all possible inputs. Source and evidence are in the <a class="link-arrow" href="{GITHUB_EXAMPLES}">public examples repository</a>; the demos are on the <a class="link-arrow" href="/demos/">live demos</a> page.</p></div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">Tiers</p><h2>Registered, Certified, Strategic.</h2>
{table}
<p class="table-note">Large-bank QService licences are sold directly and earn the 10% referral fee only. Commissions are paid quarterly by bank transfer from revenue we have collected. Terms are set in the <a class="link-arrow" href="/partners/terms/">partner agreement</a>.</p>
<h3>What we ask</h3>
<ul><li>A named S++ contact at your firm.</li><li>One pilot project, which can be a single program compared with its original, with a client or internally.</li><li>Honest claims: describe results as agreement on generated test cases, and quote performance only together with its published hardware line.</li></ul></div></section>

<section class="band"><div class="wrap"><p class="kicker">How to start</p><h2>Write to us.</h2>
<p class="section-intro">Email <a class="link-arrow" href="mailto:{SALES_EMAIL}?subject=Partner">{SALES_EMAIL}</a> with the subject &ldquo;Partner&rdquo;, and include your company name, your focus industries and the system you would like to pilot.</p></div></section>
<section class="band"><div class="wrap"><p class="kicker">Partner agreement</p><h2>Read the terms before you write.</h2>
<p class="section-intro">The agreement is short and in plain English. You accept it by e-mail or e-signature. <a class="link-arrow" href="/partners/terms/">Read the partner agreement</a></p></div></section>
{cta_band('Become an S++ partner.', 'Tell us your focus industries and the system you would like to pilot.', 'Partner')}'''
    return document('Partner program | S++ (ServPP)', 'The S++ Partner Program for integrators, consultancies and independent developers: referral fees, resale margin on S++ Enterprise and QService, and white-label AI conversion.', body, 'partners')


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
<p class="table-note">Converting a system? Send us one program and we will show you the comparison: <a href="mailto:sales@servpp.com?subject=Parity%20pilot%20(contact)">sales@servpp.com</a>. {PILOT_TERMS}</p>
<p class="table-note">Public code issues and discussions: <a href="{GITHUB_BASIC}">S++ Community</a>, <a href="{GITHUB_EXAMPLES}">examples</a>.</p></div></section>'''
    return document('Contact | S++ (ServPP)', 'Contact addresses for ServPP: sales, support, investors, billing and privacy.', body, 'contact')


def credit_card_bian():
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Open credit card platform</p><h1>BIAN 14.0 mapping table.</h1>
<p class="lead">The 26.12 release-review assessment of the open credit card platform, with the S++ source behind each row. The project repository tracks the current assessment.</p>
<div class="btn-row"><a class="btn btn-primary" href="{GITHUB_CREDIT_CARD}/blob/main/docs/bian-mapping.md">Current assessment on GitHub</a><a class="btn btn-outline" href="/credit-card/">Credit card platform</a></div></div></section>

<section class="band"><div class="wrap"><p class="kicker">Read this first</p><h2>Self-assessment, not certification.</h2>
<p class="section-intro">This table is a self-assessment by the authors of the S++ Open Credit Card Platform. It is not a BIAN certification, assessment or endorsement, and it implies no affiliation with or membership of BIAN. BIAN logos are not used.</p>
<p class="section-intro">"Mapped to BIAN Service Landscape 14.0" means only that our domains and services were named and scoped against the BIAN service domains, control records and behaviour qualifiers published in the public BIAN 14.0 OpenAPI files. The official definitions are at <a href="https://bian.org">bian.org</a> and in the <a href="https://github.com/bian-official/public">bian-official/public</a> repository (release 14.0.0). BIAN is a trademark of its owner.</p>
<p class="section-intro">Coverage is judged by us, against the issuer-side credit card scope only (acquiring, terminals, switching and network operation are out of scope), and each row cites the S++ source it rests on. Only features merged on <code>main</code> are listed.</p>
<h3>Coverage terms</h3><ul><li><strong>full</strong>: Every issuer-side behaviour qualifier we list for the service domain is built, with S++ source and native tests. Items marked out of scope for an external system are not counted against it.</li><li><strong>partial</strong>: S++ source exists, but part of the service domain is not built, is an adapter interface only, or is limited to one use case.</li><li><strong>not covered</strong>: No S++ implementation in this repository. An adapter interface declaration alone does not count as coverage.</li></ul></div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">Mapping</p><h2>35 service domains.</h2>
<div class="table-wrap" role="region" aria-label="BIAN 14.0 service domain mapping" tabindex="0"><table>
<thead><tr><th scope="col">BIAN service domain</th><th scope="col">S++ source and services</th><th scope="col">Coverage</th><th scope="col">Notes</th></tr></thead><tbody>
<tr><th scope="row">Card Authorization</th><td><code>spp/src/cardauth/model.spp</code>: authorize, setOverLimitConsent, expireHold, flagFraud; <code>spp/src/cardstandin/cardstandin.spp</code>: openStandInAllowance, authorizeStandIn</td><td>partial</td><td>Authorization, credit check, device check, recording and flagging of suspected fraud, and stand-in limits are built. PIN, CVV and 3-D Secure verification and fraud scoring exist only as typed adapter interfaces (see Adapter contracts below).</td></tr>
<tr><th scope="row">Card Transaction Tracking</th><td><code>spp/src/cardledger/model.spp</code>: postTransaction, postMerchantCredit, reverseTransaction, maintainTransactionType</td><td>partial</td><td>BIAN 14.0 publishes no operations for this domain yet, so the behaviour qualifier is taken from its 13.0 predecessor, Credit Card Position Keeping. Posting, merchant credit, reversal and type maintenance are built. Transaction list, view and manual add, and period reports, live in the converted CardDemo in spp-examples, not in this repository.</td></tr>
<tr><th scope="row">Credit Card</th><td><code>spp/src/cardaccount/model.spp</code>: openCardAccount, changeCreditLimit, changeAccountStatus, recordCreditLimitNotice; <code>spp/src/cardbilling/model.spp</code>: closeCycle, assessFee, settleDueDate, captureDailyBalance, configureBillingTerms; <code>spp/src/cardpayment/model.spp</code>: applyPayment, reversePayment, refundCreditBalance; <code>spp/src/cardsecured/cardsecured.spp</code>: assessOverdraftInterest; <code>spp/src/carddelinquency/model.spp</code>: reviewPenaltyApr</td><td>partial</td><td>Credit plan, interest, billing, fees, payment and repayment are built, including the penalty APR status and its six-monthly review. Not built: account reopening, the deferred-interest exception, minimum-payment warning figures, the same-day-each-month and non-business-day due date rules, and the APR increase limits beyond the penalty rate.</td></tr>
<tr><th scope="row">Issued Device Administration</th><td><code>spp/src/carddevice/model.spp</code>: issueCard, replaceCard, activateCard, correctCard</td><td>partial</td><td>Device assignment is built. PIN assignment exists only as a typed adapter interface.</td></tr>
<tr><th scope="row">Issued Device Tracking</th><td><code>spp/src/carddevice/model.spp</code>: reportCardStatus</td><td>partial</td><td>Internal notification of card status is built. Reporting status to a network or bureau exists only as a typed adapter interface.</td></tr>
<tr><th scope="row">Card Case</th><td><code>spp/src/carddispute/model.spp</code>: openDispute, acknowledgeDispute, raiseChargeback, resolveDispute, openIssuerClaim, resolveIssuerClaim</td><td>partial</td><td>Resolution, chargeback, claims and defenses against the issuer, and the unauthorized-use liability cap are built. Network arbitration is not covered. Settling the chargeback receivable with the network is in Card Financial Settlement.</td></tr>
<tr><th scope="row">Card Clearing</th><td><code>spp/src/cardclearing/model.spp</code>: ingestPresentment; <code>spp/src/cardclearing/file-controls.spp</code>: verifyClearingFile; <code>spp/src/cardbilling/clearing-fx.spp</code>: foreign-exchange conversion</td><td>partial</td><td>Issuer-side intake, matching, foreign-exchange conversion and reconciliation are built. Network routing and addressing are not covered.</td></tr>
<tr><th scope="row">Card Financial Settlement</th><td><code>spp/src/cardclearing/model.spp</code>: settleWithNetwork, settleChargebackWithNetwork, openIssuerFunding, openClearingNetwork; <code>spp/src/cardclearing/file-controls.spp</code>: verifySettlementFile</td><td>full</td><td>Issuer-side net settlement with the network, settlement file verification and settlement of the chargeback receivable are built and tested. The network side is out of scope for this platform.</td></tr>
<tr><th scope="row">Delinquent Account Handling</th><td><code>spp/src/carddelinquency/model.spp</code>: ageAccount, recordDelinquencyContact, openCollectionPlan, recordPlanInstallment, defaultCollectionPlan</td><td>full</td><td>Assessment (days past due derived from the statement history and payments), contact notices and payment arrangements are built.</td></tr>
<tr><th scope="row">Card Collections</th><td><code>spp/src/carddelinquency/model.spp</code>: chargeOff, recoverAfterChargeOff, reageAccount, placeWithAgency, openChargeOffLoss</td><td>full</td><td>Charge-off, recovery, re-aging and placement with an external agency are built. Delivery to the agency goes through an adapter.</td></tr>
<tr><th scope="row">Reward Points Account</th><td><code>spp/src/cardrewards/model.spp</code>: openPointsAccount, openPointsPool, expirePoints, maintainRewardProgram, maintainRewardRule</td><td>full</td><td>Points accounts, the points pool (a third conservation space, separate from money) and expiry by lot are built.</td></tr>
<tr><th scope="row">Reward Points Awards and Redemption</th><td><code>spp/src/cardrewards/model.spp</code>: awardPoints, reversePoints, redeemPoints; <code>spp/src/cardrewards/catalogue.spp</code>: maintainRewardAward, redeemRewardAward</td><td>full</td><td>Award, take-back and redemption for a statement credit or a catalogue award are built. Fulfilment of a catalogue award is left to the front end.</td></tr>
<tr><th scope="row">Product Directory</th><td><code>spp/src/cardproduct/model.spp</code>: registerCardProduct</td><td>full</td><td>Card product parameters: APR per balance segment, fees, grace days, minimum-payment rule and hold expiry.</td></tr>
<tr><th scope="row">Product Design</th><td><code>spp/src/cardproduct/model.spp</code>: publishProductRevision, scheduleTermsChange, rejectTermsChange, applyTermsChange</td><td>full</td><td>Immutable product revisions, 45-day change notices and recorded cardholder rejection.</td></tr>
<tr><th scope="row">Sales Product Agreement</th><td><code>spp/src/cardproduct/model.spp</code>: offerOpeningDisclosure, recordCardAgreement</td><td>partial</td><td>Only what card issuance and account servicing need: disclosure delivery, cardholder acceptance and agreement retrieval. It is not a general sales agreement domain.</td></tr>
<tr><th scope="row">Payment Order Initiation</th><td><code>spp/src/cardautopay/model.spp</code>: setupAutopay, cancelAutopay, planAutopay, recordAutopayOutcome</td><td>partial</td><td>One use case only: autopay for minimum, statement balance or a fixed amount. Its output feeds <code>cardpayment.applyPayment</code>. It is not a general payment order domain.</td></tr>
<tr><th scope="row">Correspondence</th><td><code>spp/src/cardbilling/model.spp</code>: statement data and statement date (closeCycle); <code>spp/src/carddelinquency/model.spp</code>: penalty notices and contact records</td><td>partial</td><td>Produces structured facts and delivery evidence for statements and notices. Rendering and delivery are not in this repository.</td></tr>
<tr><th scope="row">Financial Accounting</th><td><code>spp/src/cardgl/model.spp</code>: openGlAccount, maintainPostingRule, bookCardEvent, closeGlDay; <code>spp/src/cardgl/reconciliation.spp</code>: reverseCardEvent</td><td>partial</td><td>Accrual postings for card events, chargeback postings, daily summary, trial balance, journal reversal and reconciliation with the network settlement control account. A full general ledger, multi-currency and period-end close are not covered.</td></tr>
<tr><th scope="row">Party Reference Data Directory</th><td>None in this repository</td><td>not covered</td><td>The customer master used by the card account comes from the converted CardDemo in spp-examples.</td></tr>
<tr><th scope="row">Customer Credit Rating</th><td><code>spp/pro/src/cardadapters/cardadapters.spp</code>: assessApplicant (typed interface)</td><td>not covered</td><td>Underwriting and the initial limit are left to the issuer's external systems; only the interface contract exists.</td></tr>
<tr><th scope="row">Credit Management</th><td><code>spp/pro/src/cardadapters/cardadapters.spp</code>: assessApplicant (typed interface)</td><td>not covered</td><td>As above.</td></tr>
<tr><th scope="row">Customer Offer</th><td>None</td><td>not covered</td><td>No S++ implementation.</td></tr>
<tr><th scope="row">Customer Product and Service Eligibility</th><td><code>spp/pro/src/cardadapters/cardadapters.spp</code>: assessApplicant (typed interface)</td><td>not covered</td><td>The interface returns eligibility and a proposed limit; the decision is external.</td></tr>
<tr><th scope="row">Fraud Evaluation</th><td><code>spp/pro/src/cardadapters/cardadapters.spp</code>: scoreFraud (typed interface)</td><td>not covered</td><td>The scoring engine is external.</td></tr>
<tr><th scope="row">Fraud Diagnosis</th><td>None</td><td>not covered</td><td>No S++ implementation.</td></tr>
<tr><th scope="row">Fraud Resolution</th><td><code>spp/pro/src/cardadapters/cardadapters.spp</code>: submitFraudCase (typed interface)</td><td>not covered</td><td>Fraud case handling is external.</td></tr>
<tr><th scope="row">Party Authentication</th><td>None</td><td>not covered</td><td>Operator sign-on exists only in the converted CardDemo demo.</td></tr>
<tr><th scope="row">Customer Access Entitlement</th><td>None</td><td>not covered</td><td>User administration exists only in the converted CardDemo demo.</td></tr>
<tr><th scope="row">Card Transaction Capture</th><td>None</td><td>not covered</td><td>Acquirer side, out of scope.</td></tr>
<tr><th scope="row">Card Transaction Switch</th><td>None</td><td>not covered</td><td>Network side, out of scope.</td></tr>
<tr><th scope="row">Card Terminal Administration</th><td>None</td><td>not covered</td><td>Acquirer side, out of scope.</td></tr>
<tr><th scope="row">Card Terminal Operation</th><td>None</td><td>not covered</td><td>Acquirer side, out of scope.</td></tr>
<tr><th scope="row">Card e-Commerce Gateway</th><td>None</td><td>not covered</td><td>Acquirer side, out of scope.</td></tr>
<tr><th scope="row">Merchant Acquiring Facility</th><td>None</td><td>not covered</td><td>Acquirer side, out of scope.</td></tr>
<tr><th scope="row">Card Network Participant Facility</th><td>None</td><td>not covered</td><td>Network operation, out of scope.</td></tr>
</tbody></table></div>
<p class="table-note">Of the 35 service domains listed, 18 have S++ implementation (7 full, 11 partial) and 17 are not covered: 7 are acquirer or network side and out of scope, and 10 are delegated to external systems through typed adapter interfaces or sit in the converted CardDemo outside this repository.</p>
<ul class="table-note"><li>Paths are relative to the repository root. Adapter contracts (<code>spp/pro/src/cardadapters</code>) are a separate package that the Community build does not include; they declare interfaces only.</li><li>The service names in the second column are S++ scenarios (or, where marked, other services) in the cited file.</li><li>Card Transaction Tracking: BIAN 14.0 publishes no operations for it yet; the behaviour qualifier comes from the 13.0 file of its predecessor, Credit Card Position Keeping.</li></ul>
<p class="table-note"><a class="link-arrow" href="{GITHUB_CREDIT_CARD}/blob/main/docs/coverage-matrix.md">Coverage matrix at behaviour qualifier level</a></p></div></section>
{cta_band('Build on it, or talk to us.', 'Use the platform as a reference, contribute, or ask how S++ Enterprise fits a card issuer.')}'''
    return document('BIAN 14.0 mapping | Open credit card platform | S++ (ServPP)', 'Self-assessed mapping of the open S++ credit card platform to BIAN 14.0 service domains: full, partial or not covered, with the S++ source for each. Not a BIAN certification.', body, 'credit-card')


def credit_card():
    body = f'''
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Open source &middot; Apache-2.0</p><h1>An open credit card platform. S++ is the requirement.</h1>
<p class="lead">An issuer-side credit card platform written in S++ and mapped to BIAN 14.0. There is no separate rule catalogue to keep in step with the code: the S++ sources are the requirements, concise enough for a business reviewer to read. S++ is the language of value, and this is what it looks like in a regulated, value-moving industry.</p>
<div class="btn-row"><a class="btn btn-primary" href="{GITHUB_CREDIT_CARD}">spp-credit-card on GitHub</a><a class="btn btn-outline" href="{CC_SANDBOX}">Try the live API sandbox</a><a class="btn btn-outline" href="/demos/credit-card/">Read the walkthrough</a><a class="btn btn-outline" href="/get-started/">Get S++ Community</a></div></div></section>

<section class="band"><div class="wrap"><p class="kicker">Status</p><h2>Runs today on S++ Community.</h2>
<div class="grid grid-3">
<div class="card"><div class="stat">630</div><p class="stat-label">S++ test cases, all passing on the native runtime, on Spring Boot with MyBatis and on TypeScript (NestJS and Kysely)</p></div>
<div class="card"><div class="stat">BIAN 14.0</div><p class="stat-label">service landscape; Card Transaction Tracking replaces the earlier Credit Card Position Keeping domain</p></div>
<div class="card"><div class="stat">Apache-2.0</div><p class="stat-label">licence; third-party sources keep their own, listed in the licence register</p></div></div>
<p class="section-intro" style="margin-top:24px">Runs today on S++ Community: 24 domain packages and 229 scenarios compile on all three targets. The project reports 630 test cases across 62 files, all passing on native Java, Spring Boot with MyBatis (H2) and TypeScript on NestJS and Kysely (Node 22, PostgreSQL 16), with zero failures or skips. The S++ Enterprise deployment is planned, not yet available.</p></div></section>

<section class="band band-white"><div class="wrap"><p class="kicker">Live sandbox</p><h2>Call the platform from your browser.</h2>
<p class="section-intro">The sandbox runs the generated Spring Boot service with its OpenAPI description. Pick an operation, click <strong>Fill with AI</strong> to get a request that points at the demo records, then <strong>Execute</strong>. The data is demo data only and is reset every day at 03:00 UTC, so a one-time operation (activating a card, reversing a demo transaction) may already have been used until the next reset.</p>
<div class="btn-row"><a class="btn btn-dark" href="{CC_SANDBOX}">Open the API sandbox</a></div></div></section>

<section class="band"><div class="wrap"><p class="kicker">Scope</p><h2>Issuer side, end to end.</h2>
<ul>
<li>Card accounts, authorization decisions, transaction posting, statements, interest, fees, payments, disputes, delinquency and rewards. Acquiring, terminals, switching and network operation are out of scope.</li>
<li><strong>Credit and money.</strong> The credit line and the money are separate conservation spaces. Authorization hold, release, posting, payment, fees and interest are transfers in those spaces, and a reversal is the reverse transfer.</li>
<li><strong>Rule sources.</strong> The public AWS CardDemo (Apache-2.0), already converted to S++ (<a href="/demos/#carddemo">CardDemo evidence</a>), Apache Fineract concepts, and US Regulation Z (12 CFR 1026) with the Credit CARD Act, designed from the regulation text.</li>
<li>Deliberate departures from CardDemo behaviour are documented in the repository.</li>
<li><strong>BIAN 14.0 mapping.</strong> The project maintains a <a href="{GITHUB_CREDIT_CARD}/blob/main/docs/bian-mapping.md">self-assessment against 35 BIAN service domains</a>. The <a href="/credit-card/bian-mapping/">release-review assessment</a> records the earlier coverage.</li></ul>
<div class="btn-row"><a class="btn btn-dark" href="{GITHUB_CREDIT_CARD}">Browse the source</a><a class="btn btn-outline" href="/product/">The language</a><a class="btn btn-outline" href="/editions/">Editions</a></div></div></section>
{video_section('Video', 'Postings across business domains.', 'How S++ keeps postings consistent when a card repayment crosses business domains. The platform is mapped to BIAN Service Landscape 14.0 (a self-assessment, not a certification).', ['BIAN-01'], ' band-white')}
{banking_band()}
{cta_band('Build on it, or talk to us.', 'Use the platform as a reference, contribute, or ask how S++ Enterprise fits a card issuer.')}'''
    return document('Open credit card platform | S++ (ServPP)', 'An open-source, Apache-2.0 issuer-side credit card platform written in S++ and mapped to BIAN 14.0. S++ is the requirement: 24 domain packages and 229 scenarios, with 630 tests passing on the native, Spring Boot with MyBatis and TypeScript targets.', body, 'credit-card')


def string_operator_table():
    rows = [
        ('<code>a + b</code>', 'Concatenation. One side is text; the other may be text, a number or a character. Numbers convert as in Java (a decimal keeps its scale and may print as <code>1E+3</code>).', 'null joins as empty text'),
        ('<code>a ~= b</code>', 'Equality with ASCII letters A&ndash;Z compared case-insensitively; everything else as <code>==</code>.', 'as <code>==</code>'),
        ('<code>&lt; &lt;= &gt; &gt;=</code>', 'Order text by code point after padding with spaces (unchanged). Collation belongs in APP.', 'null rejects with <code>SPP_TEXT_NULL</code>'),
        ('<code>s.length</code>', 'Number of Unicode code points.', 'null is 0'),
        ('<code>s.isDigital</code>', 'True for a plain ASCII decimal <code>-?d+(.d+)?</code>: no spaces, no <code>+</code>, no exponent, no grouping.', 'null and empty text are false'),
        ('<code>s.lower</code>, <code>s.upper</code>', 'The text with ASCII letters A&ndash;Z converted to a&ndash;z (or the reverse). Every other character, such as &eacute;, &szlig; or Chinese, is unchanged, consistent with <code>a ~= b</code>. The result is text.', 'null is empty text'),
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
        'shortage': ('/cobol-developer-shortage/', 'COBOL developer shortage and succession planning'),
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


def cobol_developer_shortage():
    title = 'COBOL developer shortage and succession planning'
    description = 'What GAO reports say about COBOL staffing and how to preserve business rules through a tested modernization.'
    faq, head = faq_section([
        ('Is there a COBOL developer shortage?',
         'US GAO reports document recruitment and succession difficulties in specific federal legacy systems. The evidence describes those systems and their agencies.'),
        ('Does COBOL have a future?',
         'An organization can continue operating a COBOL application while it has the skills, tests and support to change it safely.'),
        ('What are the alternatives to maintaining an existing COBOL stack?',
         'Rehosting keeps the program on a different platform. A rewrite replaces it. Translation or business-rule extraction moves selected behavior into a different implementation. Each approach has different requirements for validation and support.'),
        ('Can AI help convert COBOL to Java?',
         'AI can assist with analysis and translation. Comparing the generated implementation with the original on agreed test cases supplies evidence for the converted scope.'),
        ('How can we start a COBOL modernization project?',
         'Choose a bounded capability, agree on the source version and acceptance cases, and compare the original and replacement before expanding the scope.'),
    ])
    body = f"""
<section class="hero hero-sub"><div class="wrap"><p class="kicker">Legacy modernization</p><h1>{title}</h1>
<p class="lead">When the people who maintain a legacy system leave, a successor needs to understand the rules behind its decisions. A modernization project can make those rules easier to review and test.</p></div></section>
<section class="band"><div class="wrap"><div class="prose">
<h2>What the GAO found</h2>
<p>In 2019, the US Government Accountability Office noted a shrinking pool of people with the skills to support the Department of Education&rsquo;s COBOL system. Its July 2025 review identified 11 critical federal systems that needed modernization. Eight used outdated languages. The two Treasury systems used COBOL and assembly. <a href="https://www.gao.gov/products/gao-19-471">2019 GAO report</a> &middot; <a href="https://www.gao.gov/products/gao-25-107795">2025 GAO report</a></p>
<h2>Preserve the business rules</h2>
<p>Consider an entitlement calculation that depends on dates, rounding, account status and policy exceptions. A successor needs to distinguish intended policy, historical workarounds and known defects. Record that evidence alongside tests that make the consequences of a change visible.</p>
<p>Assess the system&rsquo;s operational risk and succession plan before choosing an approach. Training and tests can sustain a stable application. Rehosting changes its infrastructure. Rewriting replaces the implementation. Translation and rule extraction can move a bounded capability while preserving tested behavior.</p>
<h2>Verify a conversion with the original program</h2>
<p>With S++, selected COBOL business rules are expressed in reviewable source and compiled to Java. Choose representative inputs and equivalent starting data. Run both programs, then compare results, rejections and persistent state. Review each difference and record any approved change with the acceptance evidence.</p>
<p>Our <a href="/cobol-to-java/">COBOL-to-Java conversion page</a> explains the workflow. The <a href="/ai-legacy-migration/">AI-assisted legacy migration guide</a> explains how to use differential testing to review a conversion.</p>
</div></div></section>
{faq}
{related('shortage')}
"""
    return document(title + ' | S++ (ServPP)', description, body, 'conversion', extra_head=head)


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
<tr><th scope="row">CardDemo COADM01C (admin menu)</th><td class="num">288</td><td class="num">17</td></tr>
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
<div class="split"><div>{code(SNIPPET_ADMIN_MENU, 'SPP: CardDemo COADM01C (17 S++ lines, 288 COBOL lines)')}</div>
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



# Public spp-examples main snapshot for the excerpts and differential test records.
# Excerpts retain the licenses of their linked demo sources.
INDUSTRY_SOURCE_REV = 'f0ed5cc6082b26da06bd3b2b27a371cc03d9995f'

INDUSTRIES = {
    'retail-ecommerce': {
        'name': 'Retail & e-commerce',
        'problem': 'A checkout has to apply discounts in the right order, respect currency rounding, and keep refunds traceable to the amounts actually charged.',
        'rule': 'Cap a percentage discount at the order total',
        'excerpt': ('demos/solidus/spp/solidus.spp', 'L187-L191', '''atomic calculate flatPercentItemTotal(FlatPercent, Cur, Result) {
    cur.code = flatPercent.orderCurrency;
    currencyExponent;
    result.amount = min((flatPercent.amount * flatPercent.percent / PERCENT).roundHalfUp(cur.exponent), flatPercent.amount);
}'''),
        'conservation': 'The Solidus rule calculates the discount. At settlement, a quantum transfer can debit the captured amount from one balance and credit the same amount to another. A refund can move the refunded amount back, keeping both sides of the posting in balance.',
        'demo': 'Solidus pricing and promotions',
        'license': 'BSD-3-Clause',
        'upstream': 'https://github.com/solidusio/solidus',
        'evidence': 'demos/solidus/evidence/difftest.txt',
        'result': '9,000 cases and 0 differences against the original Ruby for the converted promotion, tax and eligibility rules.',
    },
    'insurance': {
        'name': 'Insurance',
        'problem': 'Policy teams need consistent rules for creating, finding and updating policies across product lines, with predictable outcomes when a request is incomplete.',
        'rule': 'Check that an add-policy request has a complete header',
        'excerpt': ('demos/genapp/spp/LGAPOL01.spp', 'L5-L10', '''atomic calculate decideLGAPOL01(EntryFacts, EntryDecision) {
    if (entryDecision.decision == Decision.CONTINUE && entryFacts.areaLength < PolicyHeaderLength) {
        entryDecision.decision = Decision.RETURN;
        entryDecision.returnCode = ReturnCode.SHORT_AREA;
    }
}'''),
        'conservation': 'GENAPP demonstrates policy and customer rules. An insurer can apply quantum transfers at a separate boundary for premium receipts or claim payments, so each posted amount has an equal debit and credit and a correction can be recorded as a reverse transfer.',
        'demo': 'IBM CICS GENAPP policy administration',
        'license': 'EPL-2.0',
        'upstream': 'https://github.com/cicsdev/cics-genapp',
        'evidence': 'demos/genapp/README.md#results',
        'result': '714 cases and four eight-step lifecycles, totaling 746 compared operations with 0 differences against the original COBOL.',
        'live': '/demos/#genapp',
    },
    'energy-utilities': {
        'name': 'Energy & utilities',
        'problem': 'A utility bill needs to account for all metered usage across tariff blocks, even when a billing period changes the size of those blocks.',
        'rule': 'Check that the tariff prices all metered usage',
        'excerpt': ('demos/tariff-core/spp/tariff.spp', 'L38-L46', '''atomic check blocksComplete(Allocation) {
    require(allocation.remaining <= 0, Rej.TIERS_NOT_OPEN_ENDED);
}

readonly Scenario allocate(Allocation) {
    blocksValid;
    allocateBlocks;
    blocksComplete;
}'''),
        'conservation': 'The tariff calculation checks for usage left unpriced after allocating it to blocks. If a utility models prepaid credit as a quantum balance, applying credit to a bill becomes an equal debit and credit. The public tariff comparison covers pricing and rate selection.',
        'demo': 'tariff-core stepped billing and rate selection',
        'license': 'MIT',
        'upstream': 'https://github.com/cabberley/tariff-core',
        'evidence': 'demos/tariff-core/evidence/difftest.log',
        'result': '1,280 cases per rule across three rules, 3,840 cases in all, with 0 differences against the original Python. Prorated block quantities were compared rounded half-even to 12 decimal places.',
    },
    'logistics': {
        'name': 'Logistics',
        'problem': 'Receiving, shipping and moving a lot between bins all change what a warehouse can promise. The movement record must agree with the resulting stock positions.',
        'rule': 'Move the same number of units out of one position and into another',
        'excerpt': ('demos/openboxes-stock/spp/stock.spp', 'L61-L63', '''quantum update moveUnits(Source, Destination, StockMove) {
    source.units -> destination.units : stockMove.requestedUnits;
}'''),
        'conservation': 'OpenBoxes uses stock units as the quantum. A bin transfer debits the source and credits the destination together, with a source balance bound. Receipts, issues and count adjustments move units against an external or variance position.',
        'demo': 'OpenBoxes stock movements and availability',
        'license': 'EPL-1.0',
        'upstream': 'https://github.com/openboxes/openboxes',
        'evidence': 'demos/openboxes-stock/evidence/difftest.txt',
        'result': '4,800 cases and 0 differences against the original Groovy for receipts and issues, bin transfers, counted adjustments and availability.',
    },
    'healthcare-billing': {
        'name': 'Healthcare billing',
        'problem': 'Administrative billing has to explain partial-period charges and reconcile each payment or refund against the corresponding balance.',
        'rule': 'Generate a prorated invoice line',
        'excerpt': ('demos/killbill/spp/billing.spp', 'L94-L100', '''    if (proration.toDay > start) {
        prorate;
        if (proration.ratio > 0 || proration.toDay == end) {
            invoiceItems += {kind: ItemKind.RECURRING, startDay: start, endDay: proration.toDay, rate: rate, amount: (proration.ratio * rate).roundHalfUp(billingContext.currencyScale)};
            start = proration.toDay;
        }
    }'''),
        'conservation': 'The public Kill Bill conversion demonstrates subscription invoice calculation, a building block for recurring administrative fees. In a billing ledger, quantum transfers can post receipts and refunds as equal debits and credits. The comparison covers invoice items produced by the subscription rules.',
        'demo': 'Kill Bill recurring and fixed invoice items',
        'license': 'Apache-2.0',
        'upstream': 'https://github.com/killbill/killbill',
        'evidence': 'demos/killbill/evidence/difftest.txt',
        'result': '7,697 cases and 0 differences against the original Java invoice-item generator, including proration and billing-cycle alignment.',
    },
    'public-sector-nonprofits': {
        'name': 'Public sector & nonprofits',
        'problem': 'When a grant or program budget is allocated across internal funds, finance teams need to trace where the money came from, where it went and how much remains.',
        'rule': 'Post a transfer within one asset',
        'excerpt': ('demos/formance/session/src/ledger-postings.spp', 'L150-L154', '''    for (Posting leg : settlement.between) {
        Ordinary payer = ordinaries[ledger == settlement.ledger && address == leg.source && asset == leg.asset].one;
        Ordinary payee = ordinaries[ledger == settlement.ledger && address == leg.destination && asset == leg.asset].one;
        payer.balance -> payee.balance : leg.amount;
    }'''),
        'conservation': 'Formance models each posting as a quantum transfer. Funding and spending can be represented as movements between named positions. An account floor can reject a posting group that would overspend, and movements stay balanced per asset.',
        'demo': 'Formance Ledger and Numscript',
        'license': 'MIT',
        'upstream': 'https://github.com/formancehq/ledger',
        'evidence': 'demos/formance/README.md#results',
        'result': '600 ledger sessions covering 11,952 transactions and 7,620 Numscript cases, with 0 differences against the original Go in both comparisons. The ledger sessions also checked that every asset balances across all accounts.',
    },
}


def industries_index():
    cards = ''.join(
        f'<article class="card"><h2><a class="link-arrow" href="/industries/{slug}/">'
        f'{html.escape(industry["name"])}</a></h2><p>{html.escape(industry["problem"])}</p></article>'
        for slug, industry in INDUSTRIES.items()
    )
    description = 'Explore published S++ examples for retail, insurance, utilities, logistics, healthcare billing, and public and nonprofit finance.'
    return document('Industries | S++', description, f'''
<section class="hero hero-sub"><div class="wrap">
<p class="kicker">Industries</p><h1>The language of value</h1>
<p class="lead">S++ is a language for business software in every industry. Explore public examples of how it expresses pricing rules, tracks stock and keeps transfers balanced.</p>
</div></section>
<section class="band"><div class="wrap"><div class="grid grid-3">{cards}</div></div></section>''', 'industries')


def industry_page(industry):
    name = html.escape(industry['name'])
    problem = html.escape(industry['problem'])
    path, lines, excerpt = industry['excerpt']
    source_url = f'{GITHUB_EXAMPLES}/blob/{INDUSTRY_SOURCE_REV}/{path}#{lines}'
    demo_url = f'{GITHUB_EXAMPLES}/tree/main/demos/{path.split("/")[1]}'
    evidence = industry['evidence']
    evidence_url = f'{GITHUB_EXAMPLES}/blob/{INDUSTRY_SOURCE_REV}/{evidence}'
    live_link = f'<a class="btn btn-outline" href="{industry["live"]}">Try the browser demo</a>' if 'live' in industry else ''
    return document(f'S++ for {industry["name"]}', industry['problem'], f'''
<section class="hero hero-sub"><div class="wrap">
<p class="kicker"><a href="/industries/">All industries</a></p><h1>{name}</h1>
<p class="lead">{problem}</p>
</div></section>
<section class="band band-white"><div class="wrap">
<h2>{html.escape(industry['rule'])}</h2>
{code(excerpt)}
<p class="code-cap"><a class="link-arrow" href="{source_url}"><code>{path}</code> at <code>{INDUSTRY_SOURCE_REV[:7]}</code></a> · {industry['license']}</p>
</div></section>
<section class="band"><div class="wrap">
<h2>Where conservation helps</h2>
<p class="section-intro">{html.escape(industry['conservation'])}</p>
</div></section>
<section class="band band-white"><div class="wrap">
<h2>{html.escape(industry['demo'])}</h2>
<p class="section-intro">{html.escape(industry['result'])}</p>
<div class="btn-row"><a class="btn btn-dark" href="{demo_url}">Open the S++ demo</a>
<a class="btn btn-outline" href="{evidence_url}">Read the comparison results</a>
<a class="btn btn-outline" href="{industry['upstream']}">View the upstream project</a>{live_link}</div>
</div></section>
<section class="band band-dark"><div class="wrap">
<h2>Discuss your workflow</h2>
<div class="btn-row"><a class="btn btn-primary" href="/contact/">Contact us</a>
<a class="btn btn-secondary" href="/pricing/">View pricing</a></div>
</div></section>''', 'industries')


def bank_core():
    coverage = json.loads((BANK_CORE_DATA / 'coverage.json').read_text(encoding='utf-8'))
    rows = []
    for domain in coverage['service_domains'].values():
        tests = domain['contract_tests']
        name = html.escape(domain['name'])
        operations = f"{domain['implemented']} / {domain['total_in_14_0']}" if tests else '—'
        local = f"{tests['local']['positive']} / {tests['local']['negative']}" if tests else '—'
        central = tests['centralized_qservice'] if tests else None
        qservice = f"{central['positive']} / {central['negative']}" if central else '—'
        contract = f'<a href="{domain["openapi"]}" download>YAML</a>' if domain['openapi'] else '—'
        profile = f'<a href="{domain["differences"]}">Differences</a>'
        status = 'Tested' if domain['status'] == 'live' else domain['status'].title()
        rows.append(f'<tr><th scope="row">{name}</th><td>{operations}</td><td>{status}</td>'
                    f'<td>{local}</td><td>{qservice}</td><td>{contract}</td><td>{profile}</td></tr>')
    implemented = sum(domain['implemented'] for domain in coverage['service_domains'].values())
    total = sum(domain['total_in_14_0'] or 0 for domain in coverage['service_domains'].values())
    mapped = sum(bool(domain['openapi']) for domain in coverage['service_domains'].values())
    checks = coverage['http_contract_checks']
    title = 'Bank-core capability demonstration'
    body = f"""
<section class="hero hero-sub"><div class="wrap"><h1>{title}</h1>
<p class="lead">A bank core built with S++ on the Ledger Core and mapped to BIAN Service Landscape 14.0.</p>
<div class="btn-row"><a class="btn btn-primary" href="/product/qservice/">Explore the Ledger Core</a><a class="btn btn-outline" href="mailto:{SALES_EMAIL}?subject=Ledger%20Core">Contact sales</a></div>
</div></section>

<section class="band band-white" id="coverage"><div class="wrap"><h2>Service-domain coverage</h2>
<p class="section-intro">The demonstration implements {implemented} of {total} HTTP operations across {mapped} mapped service domains. The contracts are based on BIAN Semantic APIs (Apache-2.0). The two internal payment workflow domains are exercised through Payment Order Initiation.</p>
<div class="table-wrap" role="region" aria-label="Bank-core service-domain coverage" tabindex="0"><table>
<thead><tr><th scope="col">Service domain</th><th scope="col">Implemented / BIAN 14.0</th><th scope="col">Status</th>
<th scope="col">LOCAL + / −</th><th scope="col">Centralized QService + / −</th><th scope="col">OpenAPI</th><th scope="col">Profile</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></div>
<p class="table-note">+ / − shows positive and negative HTTP contract checks. <a href="coverage.json" download>Coverage JSON</a> · <a href="coverage.md">Coverage Markdown</a> · <a href="openapi/LICENSE">Apache-2.0 license</a></p>
</div></section>

<section class="band"><div class="wrap"><h2>How it is built</h2>
<div class="grid grid-3">
<article class="card"><h3>S++ business layer</h3><p>The service core expresses account terms, lifecycle transitions and business checks in S++. Application bindings connect domain roles to their implementations.</p></article>
<article class="card"><h3>Ledger Core</h3><p>QService keeps balances in a unified quantum store and moves value through conserved transfers. A reversal is a linked reverse transfer. Recovery resolves interrupted settlements, and the service core derives position and accounting records from confirmed movements.</p></article>
<article class="card"><h3>BIAN adapter layer</h3><p>The adapter maps selected BIAN controls and behaviour qualifiers to service calls. The profile tables describe the supported fields and transport metadata.</p></article>
</div></div></section>

<section class="band band-white"><div class="wrap"><h2>Test evidence</h2>
<p>On <time datetime="{coverage['date']}">{coverage['date']}</time>, build <code>{coverage['build_commit']}</code> passed {checks['local']} LOCAL and {checks['centralized_qservice']} central QService HTTP contract checks. Recovery checks measured a conservation difference of zero.</p>
<p><a class="link-arrow" href="/bank-core/conformance-report/">Read the conformance report</a></p>
</div></section>

<section class="band"><div class="wrap"><h2>Use the Ledger Core in your application</h2>
<p>Applications in any language can call the Ledger Core through the space coordinator. Java applications can embed the coordinator. Applications in other languages can use an HTTP gateway. S++ offers the most natural way to express conserved transfers with its built-in transfer syntax. Applications can keep their existing language.</p>
<p>QService Disk edition serves small and midsize businesses. QService Enterprise provides distributed deployment for banks. API documentation available on request.</p>
<div class="btn-row"><a class="btn btn-dark" href="/product/qservice/">Ledger Core (QService)</a><a class="btn btn-outline" href="mailto:{SALES_EMAIL}?subject=Ledger%20Core">Contact sales</a></div>
</div></section>

<section class="band band-white"><div class="wrap"><p>BIAN is a trademark of its owner. This demonstration is not affiliated with or endorsed by BIAN.</p></div></section>
"""
    return document(f'{title} | S++ (ServPP)', 'An S++ bank core built on the Ledger Core and mapped to BIAN Service Landscape 14.0. Explore service-domain coverage and HTTP test results.', body)


def bank_core_conformance():
    report = (BANK_CORE_DATA / 'conformance-report.md').read_text(encoding='utf-8')
    content = markdown.markdown(report, extensions=['tables']).replace(
        '<table>', '<div class="table-wrap" role="region" aria-label="HTTP and recovery results" tabindex="0"><table>',
    ).replace('</table>', '</table></div>')
    body = f"""
<section class="band"><div class="wrap">
<p><a class="link-arrow" href="/bank-core/">Bank-core coverage</a></p>
{content}
<p><a href="/bank-core/conformance-report.md" download>Download the Markdown report</a></p>
</div></section>
"""
    return document('Bank-core conformance report | S++ (ServPP)', 'HTTP contract and recovery results for the S++ bank-core capability demonstration, built on the Ledger Core and mapped to BIAN Service Landscape 14.0.', body)


PAGES = {
    '/': home,
    '/product/': product,
    '/industries/': industries_index,
    '/product/qservice/': qservice,
    '/product/testing/': testing,
    '/conversion/': conversion,
    '/demos/': demos,
    '/videos/': videos,
    '/cobol-to-java/': cobol_to_java,
    '/cobol-developer-shortage/': cobol_developer_shortage,
    '/ai-legacy-migration/': ai_legacy_migration,
    '/cics-db2-migration/': cics_db2_migration,
    '/investors/': investors,
    '/resources/': resources,
    '/performance/': performance,
    '/editions/': editions,
    '/bank-core/': bank_core,
    '/bank-core/conformance-report/': bank_core_conformance,
    '/credit-card/': credit_card,
    '/credit-card/bian-mapping/': credit_card_bian,
    '/get-started/': get_started,
    '/partners/': partners,
    '/partners/terms/': partner_terms,
    '/contact/': contact,
    '/sdk/': sdk_index,
    '/releases/': releases_index,
    '/releases/26.12/': release_2612,
    '/reference/string-operators/': string_operators,
    '/reference/set-operators/': set_operators,
    **{f'/industries/{slug}/': lambda industry=industry: industry_page(industry)
       for slug, industry in INDUSTRIES.items()},
}


def build_site_pages(output):
    for url, render in PAGES.items():
        target = output / url.lstrip('/') / 'index.html'
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(), encoding='utf-8')
    walkthroughs = {
        'carddemo': ('AWS CardDemo', 'Review card changes and follow a bill payment in the S++ conversion of AWS CardDemo.'),
        'genapp': ('IBM GENAPP', 'Follow a motor policy through creation, update and deletion in the S++ conversion of IBM GENAPP.'),
        'exchange': ('OPEX exchange', 'Place a limit order and see how the S++ exchange reserves funds, settles fills and releases holds.'),
        'petstore': ('Petstore', 'Place, pay for and return an order in the S++ Petstore.'),
        'bank-deposit': ('Bank deposit', 'Open a deposit account, post cash and reverse the original receipt in the S++ teller demo.'),
        'credit-card': ('Credit card platform', 'Trace a purchase from authorization through posting, statement close and payment in the S++ issuer platform.'),
        'formance': ('Formance Ledger', 'Follow a Numscript send through source limits, allotments and postings in the S++ slice.'),
        'ofbiz-bom': ('Apache OFBiz manufacturing', 'Expand an effective-dated bill of materials and roll up component quantities in S++.'),
        'eshop': ('eShop ordering', 'Follow the S++ ordering aggregate through line validation, payment and dispatch.'),
    }
    for slug, (name, description) in walkthroughs.items():
        source = BASE / 'walkthroughs' / f'{slug}.md'
        content = markdown.markdown(source.read_text(encoding='utf-8'), extensions=['fenced_code', 'toc'])
        title = f'{name} walkthrough'
        body = (f'<div class="policy-content"><article class="book-article">'
                f'<p><a href="/demos/">All demos</a></p><h1>{html.escape(title)}</h1>'
                f'{content}</article></div>')
        page = document(f'{title} | S++ (ServPP)', description, body, 'demos',
                        '<link rel="stylesheet" href="/book.css">')
        target = output / 'demos' / slug / 'index.html'
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(page, encoding='utf-8')
    for static_page, section in [('examples/index.html', 'demos'), ('guide/index.html', 'resources')]:
        page = output / static_page
        if page.exists():
            apply_chrome(page, section)
    print(f'Built {len(PAGES) + len(walkthroughs)} site pages (demos_live={CONFIG["demos_live"]})')
