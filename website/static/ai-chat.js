/* S++ AI Chat widget (A-478). PREVIEW BUILD: talks to POST /api/chat on the same origin (server-sent events).
 * The endpoint answers 503 while the site's chat switch is off; the widget then shows "offline" and never fakes an answer.
 * No cookies of its own; the only state is a random per-tab session id in sessionStorage. The one third-party script is
 * Cloudflare Turnstile (bot check), loaded only when /ai-chat-config.json carries a sitekey. Without a valid token the
 * gateway answers from the local model only (never Claude) and with a stricter limit. */
(function () {
  if (document.getElementById('aic-root')) return;
  var API = '/api/chat', MAXQ = 500, SITE = 'https://servpp.com';
  var css = document.createElement('link'); css.rel = 'stylesheet'; css.href = '/ai-chat.css'; document.head.appendChild(css);
  var root = document.createElement('div'); root.id = 'aic-root';
  root.innerHTML = '<button class="aic-fab" aria-expanded="false" aria-controls="aic-panel"><i></i>Ask S++</button>' +
    '<section class="aic-panel" id="aic-panel" role="dialog" aria-label="Ask S++ assistant"><div class="aic-head"><div><strong>Ask S++</strong><small>ANSWERS FROM SITE AND BOOK ONLY</small></div><button class="aic-close" aria-label="Close chat">&times;</button></div>' +
    '<div class="aic-banner" role="note"><b>AI answers may be wrong; sources are linked.</b> Check the cited page before relying on an answer.</div>' +
    '<div class="aic-body" aria-live="polite"><p class="aic-msg aic-bot aic-hello">Hi. I answer questions about S++ using only this website and the book, and I cite the page behind every sentence.</p></div>' +
    '<div class="aic-foot"><form class="aic-input"><input type="text" maxlength="' + MAXQ + '" autocomplete="off" placeholder="Ask about S++" aria-label="Your question"><button type="submit">Send</button></form>' +
    '<p class="aic-note">Do not enter personal or confidential data. Questions are kept 7 days, then deleted. If the local model cannot answer, your question may be sent to Anthropic\'s API (Claude) to be answered. A Cloudflare Turnstile check protects the chat from bots. <a href="/privacy/#ai-chat">Privacy</a></p></div></section>';
  document.body.appendChild(root);
  var fab = root.querySelector('.aic-fab'), panel = root.querySelector('.aic-panel'), body = root.querySelector('.aic-body'),
      form = root.querySelector('.aic-input'), input = form.querySelector('input'), send = form.querySelector('button'),
      banner = root.querySelector('.aic-banner'), online = null, busy = false;
  var sid = null;
  try { sid = sessionStorage.getItem('aic-sid'); if (!sid) { sid = Math.random().toString(16).slice(2) + Date.now().toString(16); sessionStorage.setItem('aic-sid', sid); } } catch (e) { sid = Math.random().toString(16).slice(2); }

  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text) n.textContent = text; return n; }
  function scroll() { body.scrollTop = body.scrollHeight; }
  function safeUrl(u) { if (typeof u !== 'string' || u.indexOf(SITE + '/') !== 0) return null; return u.slice(SITE.length); }

  function setOnline(v) {
    online = v; panel.classList.toggle('offline', !v);
    input.disabled = send.disabled = !v || busy;
    input.placeholder = v ? 'Ask about S++' : 'Assistant offline';
    if (!v) {
      banner.innerHTML = '';
      banner.appendChild(el('b', '', 'The chat is offline right now. '));
      banner.appendChild(document.createTextNode('Search the '));
      var a = el('a', '', 'book'); a.href = '/book/'; banner.appendChild(a);
      banner.appendChild(document.createTextNode(' or write to sales@servpp.com.'));
    } else {
      banner.innerHTML = '';
      banner.appendChild(el('b', '', 'AI answers may be wrong; sources are linked.'));
      banner.appendChild(document.createTextNode(' Check the cited page before relying on an answer.'));
    }
  }
  // availability probe: GET answers 405 when the endpoint is on, 503 (JSON) while the switch is off, anything else = offline
  function probe() {
    return fetch(API, { method: 'GET', cache: 'no-store' }).then(function (r) { setOnline(r.status === 405); }, function () { setOnline(false); });
  }

  function toggle(open) {
    panel.classList.toggle('open', open); fab.setAttribute('aria-expanded', String(open));
    if (open) { probe().then(function () { if (online) input.focus(); }); } else { fab.focus(); }
  }
  fab.addEventListener('click', function () { toggle(!panel.classList.contains('open')); });
  root.querySelector('.aic-close').addEventListener('click', function () { toggle(false); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && panel.classList.contains('open')) toggle(false); });

  function badge(box, res) {
    var label, cls = 'aic-tier';
    if (res.refusal === 'busy') { label = 'BUSY'; cls += ' ref'; }
    else if (res.refusal === 'session') { label = 'DAILY LIMIT REACHED'; cls += ' ref'; }
    else if (res.refused) { label = 'CANNOT ANSWER'; cls += ' ref'; }
    else if (res.tier === 2) { label = 'ANSWERED BY CLAUDE'; cls += ' esc'; }
    else { label = 'LOCAL MODEL'; }
    var b = el('span', cls, label); box.insertBefore(b, box.firstChild);
    if (res.verified === false) { var u = el('p', 'aic-status', 'The bot check did not complete, so this answer comes from the local model only.'); box.insertBefore(u, b.nextSibling); }
  }

  function renderSources(box, sources, links) {
    var src = el('div', 'aic-src');
    (sources || []).forEach(function (s) {
      var u = safeUrl(s.url); if (!u) return;
      var d = document.createElement('div'); d.appendChild(document.createTextNode('[' + s.n + '] '));
      var a = el('a', '', s.heading && s.heading !== s.title ? s.title + ' / ' + s.heading : (s.title || u)); a.href = u; d.appendChild(a); src.appendChild(d);
      (links[s.n] || []).forEach(function (x) { x.href = u; x.title = s.title; });
    });
    if (src.firstChild) box.appendChild(src);
  }

  // Cloudflare Turnstile (managed, shown only if Cloudflare needs interaction). One fresh token per question; any failure
  // simply sends no token, and the gateway then answers from the local model only.
  var tsKey = null, tsId = null, tsHost = null, tsLoading = null;
  function loadTurnstile() {
    if (tsLoading) return tsLoading;
    tsLoading = fetch('/ai-chat-config.json', { cache: 'no-cache' }).then(function (r) { return r.ok ? r.json() : {}; }).then(function (c) {
      tsKey = c && typeof c.turnstile_sitekey === 'string' ? c.turnstile_sitekey : '';
      if (!tsKey) return false;
      return new Promise(function (res) {
        window.__aicTsReady = function () { res(true); };
        var s = document.createElement('script');
        s.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=__aicTsReady'; s.async = true;
        s.onerror = function () { res(false); }; document.head.appendChild(s);
        setTimeout(function () { res(!!window.turnstile); }, 8000);
      });
    }).catch(function () { return false; });
    return tsLoading;
  }
  function getToken() {
    return loadTurnstile().then(function (ok) {
      if (!ok || !window.turnstile) return '';
      return new Promise(function (resolve) {
        var done = false;
        function fin(t) { if (!done) { done = true; resolve(t || ''); } }
        if (!tsHost) { tsHost = el('div', 'aic-ts'); root.querySelector('.aic-foot').insertBefore(tsHost, form); }
        try {
          if (tsId !== null) { window.turnstile.reset(tsId); }
          else { tsId = window.turnstile.render(tsHost, { sitekey: tsKey, appearance: 'interaction-only', execution: 'execute',
                   callback: fin, 'error-callback': function () { fin(''); }, 'timeout-callback': function () { fin(''); } }); }
          window.turnstile.execute(tsId);
        } catch (e) { fin(''); }
        setTimeout(function () { fin(''); }, 15000);
      });
    });
  }

  function ask(q) {
    busy = true; input.disabled = send.disabled = true;
    body.appendChild(el('p', 'aic-msg aic-user', q));
    var box = el('div', 'aic-msg aic-bot'), status = el('p', 'aic-status', 'Searching the site and book...');
    box.appendChild(status); body.appendChild(box); scroll();
    var links = {}, got = false;
    function onEvent(ev, data) {
      if (ev === 'sentence') {
        got = true; if (status.parentNode) status.parentNode.removeChild(status);
        var p = el('p', '', (data.text || '') + ' ');
        (data.cites || []).forEach(function (k) {
          var sup = document.createElement('sup'), a = el('a', '', '[' + k + ']'); sup.appendChild(a); p.appendChild(sup);
          (links[k] = links[k] || []).push(a);
        });
        box.appendChild(p);
      } else if (ev === 'done') {
        if (status.parentNode) status.parentNode.removeChild(status);
        badge(box, data); renderSources(box, data.sources, links);
        if (!got) box.appendChild(el('p', '', 'No answer was returned.'));
      }
      scroll();
    }
    function fail(msg) {
      if (status.parentNode) status.parentNode.removeChild(status);
      box.appendChild(el('p', '', msg)); scroll();
    }
    function finish() { busy = false; if (online) { input.disabled = send.disabled = false; input.focus(); } }
    function parse(buf) {          // returns the unparsed rest
      var parts = buf.split('\n\n'), rest = parts.pop();
      parts.forEach(function (blk) {
        var ev = 'message', data = '';
        blk.split('\n').forEach(function (l) { if (l.indexOf('event: ') === 0) ev = l.slice(7); else if (l.indexOf('data: ') === 0) data += l.slice(6); });
        if (!data) return;
        try { onEvent(ev, JSON.parse(data)); } catch (e) { /* ignore a malformed event */ }
      });
      return rest;
    }
    getToken().then(function (tok) {
      var h = { 'Content-Type': 'application/json', 'Accept': 'text/event-stream' };
      if (tok) h['X-Turnstile-Token'] = tok;
      return fetch(API, { method: 'POST', headers: h, body: JSON.stringify({ question: q, session: sid, stream: true }) });
    })
      .then(function (r) {
        if (r.status === 503) { setOnline(false); fail('The chat is offline right now.'); return; }
        if (r.status === 429) { fail('Too many questions in a short time. Please wait a minute and try again, or browse the book.'); return; }
        if (!r.ok) { fail('The assistant could not be reached (' + r.status + ').'); return; }
        if (!r.body || !r.body.getReader) { return r.text().then(function (t) { parse(t + '\n\n'); }); }
        var rd = r.body.getReader(), dec = new TextDecoder(), buf = '';
        return (function pump() {
          return rd.read().then(function (x) {
            if (x.done) { parse(buf + '\n\n'); return; }
            buf = parse(buf + dec.decode(x.value, { stream: true })); return pump();
          });
        })();
      })
      .catch(function () { setOnline(false); fail('The chat is offline right now.'); })
      .then(finish);
  }
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var q = input.value.trim(); if (!q || busy || !online) return;
    input.value = ''; ask(q.slice(0, MAXQ));
  });
  setOnline(false);   // until the first probe says otherwise
})();
