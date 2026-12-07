// Walkthrough landing page checks. Usage: node e2e-guide.js [http://127.0.0.1:18132/demo/exchange]
const puppeteer = require(process.env.PUPPETEER_CORE || 'puppeteer-core');
const base = process.argv[2] || 'http://127.0.0.1:18132/demo/exchange';
let failures = 0;
const check = (name, ok, detail) => { if (!ok) failures++; console.log((ok ? 'PASS ' : 'FAIL ') + name + (detail ? ' (' + detail + ')' : '')); };
(async () => {
  const b = await puppeteer.launch({executablePath: process.env.CHROME || '/usr/bin/google-chrome', headless: 'new', args: ['--no-sandbox']});
  const p = await b.newPage();
  await p.setViewport({width: 1400, height: 1000});
  p.on('pageerror', e => console.log('PAGEERROR', String(e).slice(0, 200)));
  await p.goto(base + '/', {waitUntil: 'networkidle2', timeout: 60000});
  check('landing page title', /walkthrough/i.test(await p.title()), await p.title());
  const links = await p.$$eval('#nav a[data-id]', a => a.map(x => x.textContent));
  check('eight walkthrough entries in the nav', links.length === 8, links.length + ' entries');
  const btn = await p.$eval('a.btn', a => a.getAttribute('href'));
  check('primary button targets the client', btn === 'app/', btn);
  for (const id of ['deposit', 'place', 'match', 'cancel', 'tif', 'moveout', 'crash']) {
    await p.goto(base + '/#' + id, {waitUntil: 'load'});
    const shown = await p.$$eval('article.step.active', a => a.map(x => x.id));
    check('section ' + id + ' shown alone', shown.length === 1 && shown[0] === id, shown.join(','));
  }
  const pre = await p.$$eval('article pre', a => a.length);
  check('S++ snippets present', pre >= 6, pre + ' snippets');
  const text = await p.evaluate(() => document.body.textContent);
  check('hardware line present with perf numbers', /EPYC 7571/.test(text) && /fully generated code/.test(text));
  check('no LOC ratio or completion claim', !/translation is complete|lines? of Kotlin/i.test(text));
  await p.goto(base + '/', {waitUntil: 'networkidle2'});
  await Promise.all([p.waitForNavigation({waitUntil: 'networkidle2'}), p.click('a.btn')]);
  check('button opens the trading client (/panel)', new URL(p.url()).pathname.replace(/\/$/, '').endsWith('/panel') || /login/.test(p.url()), p.url());
  const body = await p.evaluate(() => document.body.innerText.length);
  check('client rendered', body > 20, body + ' chars');
  const r = await fetch(base + '/classic/', {redirect: 'manual'});
  check('/classic/ still answers (redirect to the exchange root)', r.status === 302 && /\/demo\/exchange\/$/.test(r.headers.get('location') || ''), r.status + ' ' + r.headers.get('location'));
  await b.close();
  console.log(failures === 0 ? 'E2E GUIDE RESULT: ALL PASS' : 'E2E GUIDE RESULT: ' + failures + ' FAILED');
  process.exit(failures ? 1 : 0);
})();
