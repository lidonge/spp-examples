(function () {
  'use strict';
  var API = 'api/';
  var session = sessionStorage.getItem('carddemo-session');
  var current = null;
  var cache = {};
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

  function loadSource(id) {
    var p = $('tab-source');
    function render(s) {
      p.textContent = '';
      var left = el('div', { class: 'pane' }, [el('h3', {}, [document.createTextNode('COBOL '), el('small', { text: s.cobol.file + ' (' + s.cobol.license + ')' })])]);
      s.cobol.excerpts.forEach(function (x) {
        left.appendChild(el('div', { class: 'small' }, [el('a', { href: x.url, rel: 'noopener', text: 'lines ' + x.from + '-' + x.to + ' at upstream pin' })]));
        left.appendChild(el('pre', { class: 'cobol', text: x.text }));
      });
      var right = el('div', { class: 'pane' }, [el('h3', {}, [document.createTextNode('S++ '), el('small', { text: s.spp.file + ' - scenarios: ' + s.scenarios })]), el('pre', { text: s.spp.text })]);
      p.appendChild(el('div', { class: 'cols' }, [left, right]));
    }
    if (cache[id]) return render(cache[id]);
    p.textContent = 'Loading source...';
    api('source/' + id, null, 'GET').then(function (s) { cache[id] = s; if (current === id) render(s); });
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

  Array.prototype.forEach.call(document.querySelectorAll('.tabs button'), function (b) {
    b.addEventListener('click', function () {
      Array.prototype.forEach.call(document.querySelectorAll('.tabs button'), function (x) { x.classList.toggle('active', x === b); });
      ['source', 'calls', 'changes', 'data'].forEach(function (t) { $('tab-' + t).hidden = (t !== b.getAttribute('data-tab')); });
      if (b.getAttribute('data-tab') === 'data') loadData();
    });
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
