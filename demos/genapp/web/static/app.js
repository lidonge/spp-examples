(function () {
  'use strict';
  var API = 'api/';
  var session = sessionStorage.getItem('genapp-session');
  var info = null;
  var kind = 'customer', action = 'add';
  var keys = { customerNumber: '0001000001' };
  var cache = {};
  var lastChain = [];
  var $ = function (id) { return document.getElementById(id); };

  var KINDS = [['customer', 'Customer'], ['motor', 'Motor policy'], ['endowment', 'Endowment policy'], ['house', 'House policy'], ['commercial', 'Commercial policy']];
  var ACTIONS = [['add', 'Add'], ['inquire', 'Inquire'], ['update', 'Update'], ['delete', 'Delete']];
  var DEFAULTS = {
    customer: { firstName: 'Carol', lastName: 'Demo', birthDate: '1988-07-21', houseName: 'Elm Lodge', houseNumber: '5', postcode: 'IJ56KL', homePhone: '01111222333', mobilePhone: '07111222333', email: 'carol@example.test' },
    motor: { issueDate: '2026-12-04', expiryDate: '2027-12-04', make: 'Ford', model: 'Focus', value: '12000', registration: 'AB12CDE', colour: 'Blue', engineCapacity: '1600', manufactured: '2020-05-01', accidents: '0', premium: '600' },
    endowment: { issueDate: '2026-12-04', expiryDate: '2046-12-04', fundName: 'GROWTH', term: '20', sumAssured: '50000', lifeAssured: 'Alice Example', withProfits: 'Y', equities: 'N', managedFund: 'Y' },
    house: { issueDate: '2026-12-04', expiryDate: '2027-12-04', propertyType: 'Detached', bedrooms: '3', value: '250000', houseName: 'Rose Cottage', houseNumber: '12', postcode: 'AB12CD' },
    commercial: { issueDate: '2026-12-04', expiryDate: '2027-12-04', address: '1 Market Street', postcode: 'MK12AB', latitude: '+52.000000', longitude: '-001.000000', insuredCustomer: 'Example Traders Ltd', propertyType: 'Warehouse', firePeril: '5', firePremium: '10000', crimePeril: '6', crimePremium: '12000', floodPeril: '7', floodPremium: '14000', weatherPeril: '8', weatherPremium: '16000', status: '1', rejectionReason: '' }
  };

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
      session = j.session; sessionStorage.setItem('genapp-session', session);
    });
  }

  function buildNav() {
    var nav = $('nav');
    KINDS.forEach(function (k) {
      var b = el('button', { type: 'button', 'data-kind': k[0], text: k[1] });
      b.addEventListener('click', function () { select(k[0], unsupported(k[0], action) ? 'add' : action); });
      nav.appendChild(b);
    });
  }

  function unsupported(k, a) {
    if (k === 'customer' && a === 'delete') return 'GENAPP has no customer delete (the customer menu has options 1, 2 and 4 only)';
    if (k === 'commercial' && a === 'update') return 'The commercial policy menu has no update in this conversion (add, inquire and delete only)';
    return '';
  }

  function select(k, a) {
    kind = k; action = a;
    Array.prototype.forEach.call(document.querySelectorAll('nav button'), function (b) { b.classList.toggle('active', b.getAttribute('data-kind') === kind); });
    $('title').textContent = KINDS.filter(function (x) { return x[0] === kind; })[0][1] + ': ' + ACTIONS.filter(function (x) { return x[0] === action; })[0][1].toLowerCase();
    var bar = $('actions'); bar.textContent = '';
    ACTIONS.forEach(function (x) {
      var disabled = !!unsupported(kind, x[0]);
      var b = el('button', { type: 'button', text: x[1], class: x[0] === action ? 'active' : '' });
      if (disabled) { b.disabled = true; b.title = unsupported(kind, x[0]); }
      b.addEventListener('click', function () { select(kind, x[0]); });
      bar.appendChild(b);
    });
    buildForm();
    $('out').hidden = true;
    $('tab-calls').textContent = '';
    $('tab-changes').textContent = '';
    loadChain();
  }

  function keyOnly(f) { return f.name === 'customerNumber' || f.name === 'policyNumber'; }

  function buildForm(values) {
    var form = $('form'); form.textContent = '';
    var fields = info.forms[kind];
    var sel = action === 'inquire' || action === 'delete';
    var defaults = DEFAULTS[kind] || {};
    fields.forEach(function (f) {
      var input = el('input', { name: f.name, type: 'text', maxlength: String(f.width), autocomplete: 'off' });
      var v = values && values[f.name] !== undefined ? values[f.name] : (keys[f.name] || defaults[f.name] || '');
      var assigned = action === 'add' && (f.name === 'policyNumber' || (kind === 'customer' && f.name === 'customerNumber'));
      if (assigned) v = '';
      input.value = v;
      var label = f.label + ' (' + f.width + (f.numeric ? ', digits' : '') + ')';
      if (assigned) { label += ' - assigned'; input.disabled = true; }
      form.appendChild(el('label', {}, [el('span', { text: label }), input]));
    });
    var go = el('button', { type: 'submit', class: 'primary', text: ACTIONS.filter(function (x) { return x[0] === action; })[0][1] });
    go.addEventListener('click', function (ev) { ev.preventDefault(); run(); });
    form.appendChild(go);
    if (kind === 'commercial' && action === 'inquire') {
      form.appendChild(el('p', { class: 'small', text: 'Commercial inquiry picks the key from what is filled: both keys, policy number, customer number, or postcode (clear the keys to search by postcode).' }));
    }
  }

  function values() {
    var v = {};
    Array.prototype.forEach.call($('form').querySelectorAll('input'), function (i) { if (!i.disabled) v[i.name] = i.value; });
    return v;
  }

  function run() {
    var body = { kind: kind, action: action, fields: values() };
    ensureSession().then(function () { return api('op', body); }).then(function (j) {
      if (j.code === 'NO_SESSION') { session = null; sessionStorage.removeItem('genapp-session'); return ensureSession().then(run); }
      show(j);
    }).catch(function (e) { show({ ok: false, error: String(e.message || e) }); });
  }

  function trim(s) { return String(s).replace(/\s+$/, ''); }

  function show(j) {
    $('out').hidden = false;
    var msg = $('msg'), rec = $('records');
    rec.textContent = '';
    if (!j.ok) { msg.className = 'msg err'; msg.textContent = j.error || 'Error'; return; }
    var r = j.result;
    var replies = r.replies || [];
    var last = replies.length ? replies[replies.length - 1] : null;
    if (r.abend) {
      msg.className = 'msg err';
      msg.textContent = 'The transaction abended with code ' + r.abend + '; the unit of work was rolled back (no rows changed).';
    } else if (last) {
      var text = trim(last.message || '');
      var bad = /^(Error|Customer does not exist|Please enter)/.test(text);
      var empty = text === 'No data was returned.';
      msg.className = 'msg' + (bad ? ' err' : empty ? ' empty' : '');
      msg.textContent = text || (action === 'inquire' ? 'Record found.' : 'Done.');
    } else { msg.className = 'msg empty'; msg.textContent = 'No reply.'; }
    if (last && !r.abend) {
      var t = el('table', { class: 'kv reply' });
      info.forms[kind].forEach(function (f) {
        if (last[f.name] !== undefined) t.appendChild(el('tr', {}, [el('th', { text: f.label }), el('td', { text: trim(last[f.name]) })]));
      });
      rec.appendChild(t);
      if (replies.length > 1) rec.appendChild(el('p', { class: 'small', text: 'The original program sends ' + replies.length + ' replies for this request; the last one is shown.' }));
      var good = !/^(Error|Customer does not exist|Please enter|No data)/.test(trim(last.message || ''));
      if (good) {
        ['customerNumber', 'policyNumber'].forEach(function (k) {
          if (last[k] !== undefined && /^[0-9]+$/.test(trim(last[k])) && Number(trim(last[k])) > 0) keys[k] = trim(last[k]);
        });
        if (action === 'add' || action === 'inquire') fill(last);
      }
    }
    renderCalls(r.trace || [], r.program);
    renderChanges(j.changes || {});
    loadData();
  }

  function fill(last) {
    var form = $('form');
    info.forms[kind].forEach(function (f) {
      var i = form.querySelector('input[name="' + f.name + '"]');
      if (i && last[f.name] !== undefined && !i.disabled) i.value = trim(last[f.name]);
      else if (i && last[f.name] !== undefined && f.name === 'policyNumber') { /* shown in the reply */ }
    });
  }

  function renderCalls(trace, program) {
    var pane = $('tab-calls'); pane.textContent = '';
    pane.appendChild(el('p', { class: 'small', text: 'Front end ' + program + ' called these generated S++ scenarios. Request facts go in; the filled response comes back.' }));
    if (!trace.length) pane.appendChild(el('p', { text: 'No scenario calls.' }));
    trace.forEach(function (c, n) {
      pane.appendChild(el('h3', { text: (n + 1) + '. ' + c.scenario }));
      pane.appendChild(el('div', { class: 'cols' }, [
        el('div', { class: 'pane' }, [el('h3', { text: 'request' }), el('pre', { text: JSON.stringify(c.request, null, 1) })]),
        el('div', { class: 'pane' }, [el('h3', { text: 'response' }), el('pre', { text: JSON.stringify(c.response, null, 1) })])]));
    });
  }

  function rowTable(columns, rows, cls) {
    var t = el('table', { class: 'chg-table' });
    t.appendChild(el('tr', {}, columns.map(function (c) { return el('th', { text: c }); })));
    rows.forEach(function (r) { t.appendChild(el('tr', {}, r.map(function (c) { return el('td', { class: cls || '', text: c }); }))); });
    return t;
  }

  function renderChanges(changes) {
    var pane = $('tab-changes'); pane.textContent = '';
    var names = Object.keys(changes);
    if (!names.length) { pane.appendChild(el('p', { text: 'No rows changed.' })); return; }
    pane.appendChild(el('p', { class: 'small', text: 'Real before/after of the H2 tables behind this operation. An update shows as the old row removed and the new row added. VSAM files are shown as stored (fixed-width records).' }));
    names.forEach(function (n) {
      var c = changes[n];
      pane.appendChild(el('h3', { text: n.toUpperCase() }));
      if (c.removed.length) { pane.appendChild(el('div', { class: 'small', text: 'removed' })); pane.appendChild(rowTable(c.columns, c.removed, 'del')); }
      if (c.added.length) { pane.appendChild(el('div', { class: 'small', text: 'added' })); pane.appendChild(rowTable(c.columns, c.added, 'add')); }
    });
  }

  function loadData() {
    if (!session) return;
    api('state', {}).then(function (j) {
      var pane = $('tab-data'); pane.textContent = '';
      if (!j.ok) return;
      Object.keys(j.tables).forEach(function (n) {
        var rows = j.tables[n];
        pane.appendChild(el('h3', { text: n + ' (' + (rows.length - 1) + ' rows)' }));
        if (rows.length > 1) pane.appendChild(rowTable(rows[0], rows.slice(1)));
      });
    });
  }

  // ---- source tab ----
  function chainKey() { return kind + '.' + action; }

  function loadChain() {
    var chain = info.chains[chainKey()] || [];
    lastChain = chain;
    var pane = $('tab-source'); pane.textContent = '';
    pane.appendChild(el('p', { class: 'small', text: 'Programs involved in this operation, front end first. Left: the original IBM COBOL (columns 1-72, fixed form). Right: the S++ that replaces it. Every program has its own S++ file; the shared entry and store rules are in spp/entry.spp and spp/store.spp.' }));
    var bar = el('div', { class: 'chain' });
    chain.forEach(function (p, i) {
      var b = el('button', { type: 'button', text: p, title: info.programs[p] });
      b.addEventListener('click', function () { showSource(p); });
      bar.appendChild(b);
    });
    var all = el('select', { 'aria-label': 'Any program' }, [el('option', { value: '', text: 'any of the 31 programs...' })]);
    Object.keys(info.programs).forEach(function (p) { all.appendChild(el('option', { value: p, text: p + ' - ' + info.programs[p] })); });
    all.addEventListener('change', function () { if (all.value) showSource(all.value); });
    bar.appendChild(all);
    pane.appendChild(bar);
    pane.appendChild(el('div', { id: 'source-body' }));
    if (chain.length) showSource(chain.length > 1 ? chain[1] : chain[0]);
  }

  function codeBlock(lines, cls) {
    var pre = el('pre', { class: 'source-code ' + (cls || '') });
    var width = String(lines.length).length;
    var frag = document.createDocumentFragment();
    lines.forEach(function (l, i) {
      var row = el('span', { class: 'source-line' });
      row.appendChild(el('span', { class: 'line-number', text: String(i + 1).padStart(width, ' ') + '  ' }));
      row.appendChild(document.createTextNode(l + '\n'));
      frag.appendChild(row);
    });
    pre.appendChild(frag);
    return pre;
  }

  function showSource(program) {
    Array.prototype.forEach.call(document.querySelectorAll('.chain button'), function (b) { b.classList.toggle('active', b.textContent === program); });
    var get = cache[program] ? Promise.resolve(cache[program]) : api('source/' + program, null, 'GET').then(function (j) { if (j.ok) cache[program] = j; return j; });
    get.then(function (j) {
      var body = $('source-body'); if (!body) return;
      body.textContent = '';
      if (!j.ok) { body.textContent = j.error; return; }
      var counts = j.spp.counts || {};
      var left = el('div', { class: 'pane' }, [
        el('h3', {}, [document.createTextNode('IBM COBOL: ' + j.program + ' '), el('small', { text: j.cobol.lineCount + ' lines, ' + j.cobol.license })]),
        el('div', { class: 'source-credits small' }, [el('a', { href: j.cobol.url, rel: 'noopener', text: 'upstream ' + j.cobol.file })]),
        codeBlock(j.cobol.lines, 'cobol')]);
      var right = el('div', { class: 'pane' }, [
        el('h3', {}, [document.createTextNode('S++: ' + j.spp.file + ' '), el('small', { text: j.spp.lineCount + ' lines (' + (counts.business || 0) + ' business logic, ' + (counts.definitions || 0) + ' definitions)' })]),
        el('div', { class: 'source-credits small', text: j.title + '. Based on IBM CICS GENAPP, EPL-2.0.' }),
        codeBlock(j.spp.lines, '')]);
      body.appendChild(el('div', { class: 'cols source-cols' }, [left, right]));
    });
  }

  // ---- summary ----
  function fmt(n) { return Number(n).toLocaleString('en-US'); }

  function renderSummary() {
    var s = info.summary, t = s.totals;
    var sharedBusiness = s.shared.entry.business + s.shared.store.business;
    var sharedDefs = s.shared.entry.definitions + s.shared.store.definitions;
    var sharedTotal = s.shared.entry.spp + s.shared.store.spp;
    var business = t.business + sharedBusiness, defs = t.definitions + sharedDefs, total = t.spp + sharedTotal;
    var resourceLines = Object.keys(s.resources).reduce(function (a, k) { return a + s.resources[k]; }, 0);
    var list = $('summary'); list.textContent = '';
    [['31', ' COBOL programs converted', ' (CICS, Db2, VSAM)'],
     [fmt(t.cobolLines), ' lines of COBOL', ' in those 31 programs'],
     [fmt(business), ' lines of S++ business logic', ' (scenarios and calculations) in ' + fmt(total) + ' S++ lines of 33 files, the rest are definitions, comments and blank lines'],
     [fmt(s.appLines + resourceLines), ' lines of APP / PHY binding and resources', ' counted separately'],
     ['746', ' compared operations, 0 differences', ' (714 cases + four 8-step lifecycles)']].forEach(function (x) {
      list.appendChild(el('li', {}, [el('b', { text: x[0] }), document.createTextNode(x[1]), el('span', { text: x[2] })]));
    });
    $('pin').textContent = info.upstreamPin;

    var pane = $('tab-summary'); pane.textContent = '';
    pane.appendChild(el('p', { text: 'COBOL lines are physical lines of the 31 programs of IBM GENAPP at the pinned commit (copybooks, JCL and BMS are not counted). S++ lines are physical lines of the converted files, split into business logic (Scenario and calculate blocks), definitions (Role, Enum, const), comments and blank lines. APP and PHY binding is not business logic and is counted on its own.' }));
    var t1 = el('table', {});
    t1.appendChild(el('tr', {}, ['', 'Lines'].map(function (c) { return el('th', { text: c }); })));
    [['COBOL, 31 programs', t.cobolLines], ['S++ business logic (31 program files)', t.business], ['S++ business logic (shared entry.spp, store.spp)', sharedBusiness],
     ['S++ business logic, total', business], ['S++ definitions (Role, Enum, const)', defs],
     ['S++ file headers (licence notices) and blank lines', total - business - defs],
     ['S++, all 33 files', total]].forEach(function (r) {
      t1.appendChild(el('tr', {}, [el('td', { text: r[0] }), el('td', { class: 'num', text: fmt(r[1]) })]));
    });
    pane.appendChild(t1);
    pane.appendChild(el('h3', { text: 'APP / PHY and resources (counted separately)' }));
    var t2 = el('table', {});
    t2.appendChild(el('tr', {}, ['', 'Lines'].map(function (c) { return el('th', { text: c }); })));
    t2.appendChild(el('tr', {}, [el('td', { text: 'APP declaration (spp/genapp.app)' }), el('td', { class: 'num', text: fmt(s.appLines) })]));
    Object.keys(s.resources).forEach(function (k) {
      t2.appendChild(el('tr', {}, [el('td', { text: 'app/' + k + (k.indexOf('locale') === 0 ? ' (front-end message resource)' : ' (queue and counter configuration)') }), el('td', { class: 'num', text: fmt(s.resources[k]) })]));
    });
    t2.appendChild(el('tr', {}, [el('td', { text: 'Java adapters (fixed-length COMMAREA, H2 tables, VSAM records, harness)' }), el('td', { class: 'num', text: fmt(s.adapterLines) })]));
    pane.appendChild(t2);
    pane.appendChild(el('p', { class: 'small', text: 'The Java adapters bind the generated S++ services to the fixed 32,500-byte COMMAREA, the H2 tables and simulated VSAM files during the migration; they carry no business decisions. A target platform would realise APP/PHY differently.' }));
    pane.appendChild(el('h3', { text: 'Per program' }));
    var t3 = el('table', {});
    t3.appendChild(el('tr', {}, ['Program', 'COBOL lines', 'S++ lines', 'S++ business', 'S++ definitions'].map(function (c) { return el('th', { text: c }); })));
    Object.keys(s.programs).forEach(function (p) {
      var e = s.programs[p];
      t3.appendChild(el('tr', {}, [el('td', { text: p }), el('td', { class: 'num', text: fmt(e.cobolLines) }), el('td', { class: 'num', text: fmt(e.spp) }), el('td', { class: 'num', text: fmt(e.business) }), el('td', { class: 'num', text: fmt(e.definitions) })]));
    });
    pane.appendChild(t3);
    pane.appendChild(el('p', { class: 'small', text: 'Evidence: 746 operations compared with a Java translation of the COBOL in a simulated CICS/Db2 environment; 0 differences on these fixtures. The fixtures cover 714 independent cases plus four 8-step lifecycles. The comparison covers the full 32,500-byte COMMAREA, abend code and database state. The result files are in the repository under demos/genapp/evidence. Scope: single-transaction COMMAREA and H2 semantics; real CICS screens, EBCDIC bytes, production Db2 locking and performance are out of scope.' }));
  }

  function activateTab(name) {
    Array.prototype.forEach.call(document.querySelectorAll('.tabs button'), function (b) { b.classList.toggle('active', b.getAttribute('data-tab') === name); });
    ['source', 'calls', 'changes', 'data', 'summary'].forEach(function (n) { $('tab-' + n).hidden = n !== name; });
    if (name === 'data') loadData();
  }

  Array.prototype.forEach.call(document.querySelectorAll('.tabs button'), function (b) {
    b.addEventListener('click', function () { activateTab(b.getAttribute('data-tab')); });
  });

  $('reset').addEventListener('click', function () {
    ensureSession().then(function () { return api('reset', {}); }).then(function (j) {
      keys = { customerNumber: '0001000001' };
      select(kind, action);
      $('out').hidden = false; $('records').textContent = '';
      $('msg').className = 'msg'; $('msg').textContent = j.ok ? j.message : j.error;
      loadData();
    });
  });

  api('info', null, 'GET').then(function (j) {
    info = j; buildNav(); renderSummary(); select('customer', 'add');
    ensureSession().then(loadData);
  });
})();
