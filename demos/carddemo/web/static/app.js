(function () {
  'use strict';
  var API = 'api/';
  var session = sessionStorage.getItem('carddemo-session');
  var current = null;
  var cache = {};
  var initialCobolScroll;
  var $ = function (id) { return document.getElementById(id); };

  function el(tag, attrs, children) {
    var e = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) {
      if (k === 'text') e.textContent = attrs[k]; else if (k === 'class') e.className = attrs[k]; else e.setAttribute(k, attrs[k]);
    });
    (children || []).forEach(function (c) { e.appendChild(c); });
    return e;
  }

  function api(path, body, method) {
    var headers = { 'Content-Type': 'application/json' };
    if (session) headers['X-Demo-Session'] = session;
    return fetch(API + path, { method: method || 'POST', headers: headers, body: method === 'GET' ? undefined : JSON.stringify(body || {}) })
      .then(function (r) { return r.json().then(function (j) { j.status = r.status; return j; }); });
  }

  function ensureSession() {
    if (session) return Promise.resolve();
    return api('session', {}).then(function (j) {
      if (!j.ok) throw new Error(j.error);
      session = j.session; sessionStorage.setItem('carddemo-session', session);
    });
  }

  var F = function (name, label, def, extra) { return Object.assign({ name: name, label: label, value: def || '' }, extra || {}); };

  var OPS = {
    signon: { fields: [F('userId', 'User ID', 'USER0001'), F('password', 'Password', 'PASSWORD', { type: 'password' })], buttons: [{ label: 'Sign on', primary: true }],
      help: 'COSGN00C: validates the user ID and password against the user-security file and routes administrators and regular users to different menus.' },
    account: { fields: [F('account', 'Account ID (11 digits)', '00000000001')], buttons: [{ label: 'View account', primary: true }],
      help: 'COACTVWC: account and customer detail through the card cross-reference.' },
    cardlist: { fields: [F('account', 'Account filter (11 digits, optional)'), F('card', 'Card filter (16 digits, optional)')],
      buttons: [{ label: 'Search', primary: true, extra: { action: 'Refresh' } }, { label: 'Next page', extra: { action: 'Next' }, keep: true }, { label: 'Previous page', extra: { action: 'Previous' }, keep: true }],
      help: 'COCRDLIC: seven cards per page, with account/card filters and forward/backward paging.', rowAction: 'cardview' },
    cardview: { fields: [F('account', 'Account ID (11 digits)', '00000000001'), F('card', 'Card number (16 digits)', '4000000000001000')], buttons: [{ label: 'View card', primary: true }],
      help: 'COCRDSLC: card detail by account and card number.' },
    cardupdate: { fields: [F('account', 'Account ID', '00000000001'), F('card', 'Card number', '4000000000001000')],
      buttons: [{ label: 'Load card', primary: true, extra: { action: 'Search' } }],
      help: 'COCRDUPC: load a card, edit name, status and expiry, review the change, then confirm. A confirmed update changes the card table.' },
    txnlist: { fields: [F('reference', 'Start at transaction ID (optional)')],
      buttons: [{ label: 'Search', primary: true, extra: { direction: 'Search' } }, { label: 'Next page', extra: { direction: 'Next' }, keep: true }, { label: 'Previous page', extra: { direction: 'Previous' }, keep: true }],
      help: 'COTRN00C: eleven transactions per page.', rowAction: 'txnview' },
    txnview: { fields: [F('id', 'Transaction ID (16 digits)', '0000000000000003')], buttons: [{ label: 'View transaction', primary: true }],
      help: 'COTRN01C: transaction detail.' },
    txnadd: { fields: [F('account', 'Account ID', '00000000001'), F('card', 'Card number (instead of account)'), F('type', 'Type', '01'), F('category', 'Category', '0001'),
        F('source', 'Source', 'WEB'), F('description', 'Description', 'Demo purchase', { cls: 'w-lg' }), F('amount', 'Amount (+99999999.99)', '+00000012.34'),
        F('original', 'Original date', '2026-12-01'), F('processed', 'Processed date', '2026-12-02'), F('merchant', 'Merchant ID (9 digits)', '000000123'),
        F('name', 'Merchant name', 'Demo Shop'), F('city', 'Merchant city', 'Springfield'), F('zip', 'ZIP', '97001'),
        F('confirm', 'Confirm (Y/N)', 'Y')],
      buttons: [{ label: 'Add transaction', primary: true }], help: 'COTRN02C: validates every field in the original order and writes the next transaction ID.' },
    billpay: { fields: [F('account', 'Account ID', '00000000001'), F('confirm', 'Confirm (blank = ask, Y = pay, N = cancel)', '')], buttons: [{ label: 'Submit', primary: true }],
      help: 'COBIL00C: pay the full account balance. The payment moves cents from the account to clearing in one S++ quantum transfer, so the balance cannot go wrong.' },
    types: { fields: [F('code', 'Type code (2 digits, optional)'), F('description', 'Description filter (% and _ wildcards)')],
      buttons: [{ label: 'Open', primary: true, extra: { command: 'Open' } }, { label: 'Next page', extra: { command: 'Next' }, keep: true }, { label: 'Previous page', extra: { command: 'Previous' }, keep: true }],
      help: 'COTRTLIC (Db2 version): browse transaction types with filters and paging.' }
  };

  function buildNav(list) {
    var nav = $('nav');
    list.forEach(function (o) {
      var b = el('button', { type: 'button', 'data-op': o.id, text: o.title });
      b.addEventListener('click', function () { select(o.id); });
      nav.appendChild(b);
    });
  }

  function select(id, prefill) {
    current = id;
    Array.prototype.forEach.call(document.querySelectorAll('nav button'), function (b) { b.classList.toggle('active', b.getAttribute('data-op') === id); });
    var op = OPS[id];
    $('title').textContent = document.querySelector('nav button.active').textContent;
    var form = $('form'); form.textContent = '';
    form.appendChild(el('p', { class: 'small', text: op.help }));
    form.appendChild(el('div', { class: 'break' }));
    op.fields.forEach(function (f) {
      var input = el('input', { name: f.name, type: f.type || 'text', maxlength: '120', class: f.cls || '' });
      input.value = (prefill && prefill[f.name] !== undefined) ? prefill[f.name] : f.value;
      form.appendChild(el('label', { text: f.label }, [input]));
    });
    op.buttons.forEach(function (b) {
      var btn = el('button', { type: 'submit', class: b.primary ? 'primary' : '', text: b.label });
      btn.addEventListener('click', function (ev) { ev.preventDefault(); run(b.extra || {}); });
      form.appendChild(btn);
    });
    $('out').hidden = true;
    $('tab-calls').textContent = '';
    $('tab-changes').textContent = '';
    activateTab('source');
    loadSource(id);
  }

  function values() {
    var v = {};
    Array.prototype.forEach.call($('form').querySelectorAll('input'), function (i) { v[i.name] = i.value; });
    return v;
  }

  function run(extra, direct) {
    var body = direct || Object.assign(values(), extra);
    ensureSession().then(function () { return api('op/' + current, body); }).then(function (j) {
      if (j.code === 'NO_SESSION') { session = null; sessionStorage.removeItem('carddemo-session'); return ensureSession().then(function () { return run(extra, direct); }); }
      show(j);
    }).catch(function (e) { show({ ok: false, error: String(e.message || e) }); });
  }

  function kv(obj) {
    var t = el('table', { class: 'kv' });
    Object.keys(obj).forEach(function (k) { t.appendChild(el('tr', {}, [el('th', { text: k }), el('td', { text: String(obj[k]) })])); });
    return t;
  }

  function grid(rows, onClick, hidden) {
    if (!rows.length) return el('span');
    var keys = Object.keys(rows[0]).filter(function (k) { return !(hidden || []).includes(k); });
    var t = el('table');
    t.appendChild(el('tr', {}, keys.map(function (k) { return el('th', { text: k }); })));
    rows.forEach(function (r) {
      var tr = el('tr', { class: onClick ? 'click' : '' }, keys.map(function (k) { return el('td', { text: String(r[k]) }); }));
      if (onClick) tr.addEventListener('click', function () { onClick(r); });
      t.appendChild(tr);
    });
    return t;
  }

  function show(j) {
    $('out').hidden = false;
    var msg = $('msg'), rec = $('records');
    rec.textContent = '';
    if (!j.ok) {
      msg.className = 'msg err'; msg.textContent = j.error || 'Request failed';
      if (j.status === 403) { /* not signed on */ }
      return;
    }
    $('who').textContent = j.user ? 'signed on as ' + j.user : 'not signed on';
    $('who').className = j.user ? 'who on' : 'who';
    var r = j.result;
    msg.className = 'msg' + (r.message ? '' : ' empty');
    msg.textContent = r.message || ('Outcome: ' + (r.outcome || r.diagnostic || 'OK'));
    ['account', 'customer', 'card', 'transaction', 'review'].forEach(function (k) {
      if (r[k]) { rec.appendChild(el('h3', { text: k.charAt(0).toUpperCase() + k.slice(1) })); rec.appendChild(kv(r[k])); }
    });
    var op = OPS[current];
    if (r.rows) {
      var click = op.rowAction ? function (row) { rowClick(row); } : null;
      rec.appendChild(el('p', { class: 'small', text: 'Page ' + (r.page || 1) + (r.hasNext ? ' (more available)' : '') + (click ? ' - click a row to open it' : '') }));
      rec.appendChild(grid(r.rows, click, ['position']));
    }
    if (r.phase === 'Details' && r.form) {
      var f = $('form');
      f.textContent = '';
      f.appendChild(el('p', { class: 'small', text: 'Edit the card, then press Review. Name: letters and spaces only. Status Y or N.' }));
      [['name', 'Name on card', 'w-lg'], ['active', 'Active (Y/N)'], ['month', 'Expiry month'], ['day', 'Expiry day'], ['year', 'Expiry year']].forEach(function (x) {
        var input = el('input', { name: x[0], maxlength: '60', class: x[2] || '' }); input.value = r.form[x[0]]; f.appendChild(el('label', { text: x[1] }, [input]));
      });
      [['Review', 'Review change', true], ['Search', 'Start over', false]].forEach(function (b) {
        var btn = el('button', { type: 'submit', class: b[2] ? 'primary' : '', text: b[1] });
        btn.addEventListener('click', function (ev) { ev.preventDefault(); var v = values(); if (b[0] === 'Search') { select('cardupdate'); } else { v.action = 'Review'; run(null, v); } });
        f.appendChild(btn);
      });
    }
    if (r.phase === 'AwaitingConfirmation') {
      var f2 = $('form'); f2.textContent = '';
      f2.appendChild(el('p', { class: 'small', text: 'The change is valid and waiting for confirmation.' }));
      [['Confirm', 'Confirm and save', true], ['Cancel', 'Cancel', false]].forEach(function (b) {
        var btn = el('button', { type: 'submit', class: b[2] ? 'primary' : '', text: b[1] });
        btn.addEventListener('click', function (ev) { ev.preventDefault(); if (b[0] === 'Cancel') { select('cardupdate'); } else { run(null, { action: 'Confirm' }); } });
        f2.appendChild(btn);
      });
    }
    if (r.phase === 'Completed') { var f3 = $('form'); f3.textContent = ''; var again = el('button', { type: 'button', class: 'primary', text: 'Update another card' }); again.addEventListener('click', function () { select('cardupdate'); }); f3.appendChild(again); }
    renderCalls(j.calls || [], j.input);
    renderChanges(j.changes || []);
    if (!$('tab-data').hidden) loadData();
  }

  function rowClick(row) {
    var target = OPS[current].rowAction;
    select(target, target === 'cardview' ? { account: row.account, card: row.card } : { id: row.id });
    run({});
  }

  function renderCalls(calls, input) {
    var p = $('tab-calls'); p.textContent = '';
    p.appendChild(el('p', { class: 'small', text: 'Form input sent by the page, then each generated S++ scenario call made for this operation (facts in, results out).' }));
    p.appendChild(el('h3', { text: 'Form input' }));
    p.appendChild(el('pre', { text: JSON.stringify(input, null, 2) }));
    calls.forEach(function (c) {
      p.appendChild(el('h3', { text: 'Scenario ' + c.scenario }));
      p.appendChild(el('div', { class: 'cols' }, [
        el('div', {}, [el('div', { class: 'small', text: 'request' }), el('pre', { text: JSON.stringify(c.request, null, 2) })]),
        el('div', {}, [el('div', { class: 'small', text: 'response' }), el('pre', { text: JSON.stringify(c.response, null, 2) })])]));
    });
  }

  function renderChanges(changes) {
    var p = $('tab-changes'); p.textContent = '';
    if (!changes.length) { p.appendChild(el('p', { class: 'small', text: 'This operation did not change any rows (read-only).' })); return; }
    changes.forEach(function (c) {
      var d = el('div', { class: 'chg' });
      d.appendChild(el('span', { class: 'op ' + c.op, text: c.op }));
      d.appendChild(document.createTextNode(' ' + c.table + ' key ' + c.key));
      if (c.changed) d.appendChild(kv(Object.keys(c.changed).reduce(function (a, k) { a[k] = c.changed[k].from + '  ->  ' + c.changed[k].to; return a; }, {})));
      else d.appendChild(el('pre', { text: JSON.stringify(c.after || c.before, null, 2) }));
      p.appendChild(d);
    });
  }

  function sourceListing(source, cobol, linkFor) {
    var pre = el('pre', { class: 'source-code' + (cobol ? ' cobol' : ''), tabindex: '0', 'aria-label': source.file });
    var fragment = document.createDocumentFragment();
    source.lines.forEach(function (line, index) {
      var number = index + 1;
      var row = el('span', { class: 'source-line' });
      if (cobol) {
        row.id = 'cobol-L' + number;
        if (source.highlights.some(function (r) { return number >= r.from && number <= r.to; })) row.classList.add('business-line');
      }
      row.appendChild(el('span', { class: 'line-number', text: String(number).padStart(4) + '  ' }));
      var cursor = 0;
      (source.links[number] || []).forEach(function (link) {
        row.appendChild(document.createTextNode(line.slice(cursor, link.start)));
        row.appendChild(linkFor(link, line.slice(link.start, link.end)));
        cursor = link.end;
      });
      row.appendChild(document.createTextNode(line.slice(cursor)));
      fragment.appendChild(row);
    });
    pre.appendChild(fragment);
    return pre;
  }

  function renderSource(s) {
    var panel = $('tab-source');
    var jumps = el('div', { class: 'source-jumps small' });
    var cobol;
    var flashTimer;
    function scrollToLine(number) {
      var row = $('cobol-L' + number);
      cobol.scrollTop += row.getBoundingClientRect().top - cobol.getBoundingClientRect().top - 10;
    }
    function flash(ranges, first) {
      clearTimeout(flashTimer);
      var rows = [];
      cobol.querySelectorAll('.source-flash').forEach(function (row) { row.classList.remove('source-flash'); });
      ranges.forEach(function (r) {
        for (var n = r.from; n <= r.to; n++) rows.push($('cobol-L' + n));
      });
      rows.forEach(function (row) { row.classList.add('source-flash'); });
      scrollToLine(first);
      flashTimer = setTimeout(function () {
        rows.forEach(function (row) { row.classList.remove('source-flash'); });
      }, 1600);
    }
    function cobolAnchor(text, target, action) {
      var anchor = el('a', { href: '#cobol-L' + target, text: text });
      anchor.addEventListener('click', function (event) {
        event.preventDefault();
        action();
      });
      return anchor;
    }

    cobol = sourceListing(s.cobol, true, function (link, text) {
      if (!link.page) {
        return cobolAnchor(text, link.target, function () {
          flash([{ from: link.target, to: link.target }], link.target);
        });
      }
      var url = API + 'listing/' + encodeURIComponent(link.page) + (link.target ? '#L' + link.target : '');
      var anchor = el('a', { href: url, text: text, 'aria-haspopup': 'dialog' });
      anchor.addEventListener('click', function (event) {
        if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        $('source-frame').src = url;
        $('source-dialog').showModal();
      });
      return anchor;
    });
    var spp = sourceListing(s.spp, false, function (link, text) {
      var ranges = link.ranges;
      return cobolAnchor(text, ranges[0].from, function () {
        jumps.replaceChildren(document.createTextNode('COBOL paragraphs '));
        ranges.forEach(function (range) {
          jumps.appendChild(cobolAnchor(range.name, range.from, function () { flash([range], range.from); }));
        });
        flash(ranges, ranges[0].from);
      });
    });

    function title(source) {
      return source.file.split('/').pop() + ' — ' + source.lineCount + ' lines';
    }
    var copybookCount = '+ ' + s.cobol.copybookLineCount + ' copybook lines';
    var credits = el('div', { class: 'small source-credits' }, [
      el('a', { href: s.cobol.url, rel: 'noopener', text: s.cobol.license }),
      document.createTextNode(s.cobol.unavailableIncludes.length
        ? ' · System includes unavailable: ' + s.cobol.unavailableIncludes.join(', ') : '')
    ]);
    panel.replaceChildren(el('div', { class: 'cols source-cols' }, [
      el('section', { class: 'pane' }, [
        el('h3', { text: title(s.cobol) + ' ' + copybookCount }), credits, jumps, cobol
      ]),
      el('section', { class: 'pane' }, [
        el('h3', { text: title(s.spp) }),
        el('div', { class: 'small source-credits', text: 'Scenarios ' + s.scenarios }),
        spp
      ])
    ]));
    initialCobolScroll = function () { scrollToLine(s.cobol.highlights[0].from); };
    scrollToBusinessRange();
  }

  function scrollToBusinessRange() {
    if ($('tab-source').hidden || !initialCobolScroll) return;
    initialCobolScroll();
    initialCobolScroll = null;
  }

  function loadSource(id) {
    initialCobolScroll = null;
    if (cache[id]) return renderSource(cache[id]);
    $('tab-source').textContent = 'Loading source…';
    api('source/' + id, null, 'GET').then(function (s) {
      if (!s.ok) throw new Error(s.error || 'Could not load source');
      cache[id] = s;
      if (current === id) renderSource(s);
    }).catch(function (error) {
      if (current === id && !cache[id]) $('tab-source').textContent = error.message;
    });
  }

  function loadData() {
    var p = $('tab-data');
    ensureSession().then(function () { return api('state', {}); }).then(function (j) {
      p.textContent = '';
      if (!j.ok) { p.textContent = j.error; return; }
      p.appendChild(el('p', { class: 'small', text: 'Your private copy of the data (also visible to nobody else).' }));
      Object.keys(j.tables).forEach(function (t) {
        p.appendChild(el('h3', { text: t + ' (' + j.tables[t].length + ' rows)' }));
        var rows = j.tables[t].slice(0, 40);
        if (rows.length) p.appendChild(grid(rows.map(function (r) { return r; })));
      });
    });
  }

  function activateTab(tab) {
    document.querySelectorAll('.tabs button').forEach(function (button) {
      button.classList.toggle('active', button.getAttribute('data-tab') === tab);
    });
    ['source', 'calls', 'changes', 'data'].forEach(function (name) { $('tab-' + name).hidden = name !== tab; });
    if (tab === 'source') scrollToBusinessRange();
    if (tab === 'data') loadData();
  }
  document.querySelectorAll('.tabs button').forEach(function (button) {
    button.addEventListener('click', function () { activateTab(button.getAttribute('data-tab')); });
  });
  $('source-close').addEventListener('click', function () { $('source-dialog').close(); });
  $('source-dialog').addEventListener('close', function () {
    if (!$('source-dialog').open) $('source-frame').removeAttribute('src');
  });

  $('reset').addEventListener('click', function () {
    ensureSession().then(function () { return api('reset', {}); }).then(function (j) {
      $('who').textContent = 'not signed on'; $('who').className = 'who';
      if (current) select(current);
      $('out').hidden = false; $('records').textContent = ''; $('msg').className = 'msg'; $('msg').textContent = j.message || j.error;
    });
  });

  api('info', null, 'GET').then(function (info) {
    $('pin').textContent = info.upstreamPin.slice(0, 12);
    buildNav(info.operations);
    select('signon');
  });
})();
