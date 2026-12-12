(function () {
  'use strict';
  var API = 'api/';
  var session = sessionStorage.getItem('opex-session');
  var $ = function (id) { return document.getElementById(id); };
  var busy = false;

  function el(tag, attrs, kids) {
    var e = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) { if (k === 'text') e.textContent = attrs[k]; else if (k === 'class') e.className = attrs[k]; else e.setAttribute(k, attrs[k]); });
    (kids || []).forEach(function (c) { e.appendChild(c); });
    return e;
  }
  function row(cells, cls) {
    var tr = el('tr', cls ? { class: cls } : {});
    cells.forEach(function (c) { tr.appendChild(typeof c === 'object' ? c : el('td', { text: c })); });
    return tr;
  }
  function th(cells) { var tr = el('tr'); cells.forEach(function (c) { tr.appendChild(el('th', { text: c })); }); return tr; }

  function api(path, body, method) {
    var headers = { 'Content-Type': 'application/json' };
    if (session) headers['X-Demo-Session'] = session;
    return fetch(API + path, { method: method || 'POST', headers: headers, body: method === 'GET' ? undefined : JSON.stringify(body || {}) })
      .then(function (r) { return r.json().then(function (j) { j.status = r.status; return j; }); });
  }
  function ensure() {
    if (session) return Promise.resolve();
    return api('session', {}).then(function (j) {
      if (!j.ok) throw new Error(j.error);
      session = j.session; sessionStorage.setItem('opex-session', session);
    });
  }
  function call(path, body) {
    return ensure().then(function () { return api(path, body); }).then(function (j) {
      if (j.code === 'NO_SESSION') { session = null; sessionStorage.removeItem('opex-session'); return call(path, body); }
      return j;
    });
  }
  function form(f) { var o = {}; Array.prototype.forEach.call(f.elements, function (i) { if (i.name) o[i.name] = i.value; }); return o; }

  function renderState(s) {
    var asks = $('asks'), bids = $('bids');
    asks.textContent = ''; bids.textContent = '';
    asks.className = 'asks'; bids.className = 'bids';
    asks.appendChild(th(['Price', 'Quantity', 'Orders']));
    s.asks.slice().reverse().forEach(function (l) { asks.appendChild(row([el('td', { class: 'price', text: l.price }), l.quantity, String(l.orders)])); });
    s.bids.forEach(function (l) { bids.appendChild(row([el('td', { class: 'price', text: l.price }), l.quantity, String(l.orders)])); });
    var ba = s.asks.length ? parseFloat(s.asks[0].price) : null, bb = s.bids.length ? parseFloat(s.bids[0].price) : null;
    $('spread').textContent = (ba && bb) ? 'best bid ' + s.bids[0].price + '  |  best ask ' + s.asks[0].price + '  |  spread ' + (ba - bb).toFixed(2) : 'one-sided book';
    var b = $('balances'); b.textContent = '';
    b.appendChild(th(['Trader', 'BTC avail / held', 'USDT avail / held']));
    Object.keys(s.balances).forEach(function (t) {
      var x = s.balances[t];
      b.appendChild(row([t === 'platform' ? 'platform (fees)' : t, x.BTC.available + ' / ' + x.BTC.held, x.USDT.available + ' / ' + x.USDT.held]));
    });
    $('cons').textContent = 'Conservation: BTC ' + s.conservation.BTC + '; USDT ' + s.conservation.USDT + (s.conservation.ok ? '  (balanced)' : '  (MISMATCH)') + '. Orders accepted ' + s.orderCount + ', trades ' + s.tradeCount + '.';
    var t = $('tab-trades'); t.textContent = '';
    var tt = el('table'); tt.appendChild(th(['#', 'Time', 'Taker', 'Side', 'Price', 'Quantity', 'Amount', 'Taker fee', 'Order', 'Resting order']));
    s.trades.forEach(function (x) { tt.appendChild(row([String(x.seq), x.time, x.taker, el('td', { class: x.takerSide === 'BUY' ? 'buy' : 'sell', text: x.takerSide }), x.price, x.quantity, x.amount, x.fee, x.takerOrder, x.makerOrder])); });
    t.appendChild(s.trades.length ? tt : el('p', { class: 'small', text: 'No trades yet. Send a crossing order, for example BUY 0.5 at 50020.' }));
    var o = $('tab-orders'); o.textContent = '';
    var ot = el('table'); ot.appendChild(th(['Order', 'Trader', 'Side', 'Price', 'Remaining', 'Filled', 'Status', '']));
    s.orders.forEach(function (x) {
      var btn = el('button', { type: 'button', text: 'Cancel' });
      btn.addEventListener('click', function () { cancel(x); });
      ot.appendChild(row([x.orderId, x.owner, el('td', { class: x.side === 'BUY' ? 'buy' : 'sell', text: x.side }), x.price, x.remaining, x.filled, x.status, el('td', {}, [btn])]));
    });
    o.appendChild(s.orders.length ? ot : el('p', { class: 'small', text: 'No open orders of alice or bob. Place a limit order that does not cross, e.g. BUY 0.5 at 49000.' }));
  }

  function refresh() {
    return call('state', {}).then(function (j) { if (j.ok) renderState(j.state); });
  }

  function showResult(j, target) {
    var r = target || $('result');
    r.hidden = false;
    if (!j.ok) { r.className = 'result err'; r.textContent = j.error; return; }
    if (j.load) return;
    if (j.accepted === false) { r.className = 'result err'; r.textContent = 'Rejected: ' + (j.message || j.diagnostic) + ' (' + j.diagnostic + ')'; }
    else {
      var t = j.ticket || {};
      var fills = (t.fills || []).length;
      r.className = 'result';
      r.textContent = t.orderId ? ('Order ' + t.orderId + ' ' + t.status + ', remaining ' + (t.remaining === undefined ? '0' : String(t.remaining).replace(/\.?0+$/, '') || '0') + ', ' + fills + ' fill(s).') : 'Done.';
      if (j.note) r.textContent += ' ' + j.note;
    }
    if (j.call) { $('callBox').hidden = false; $('callReq').textContent = JSON.stringify(j.call.request, null, 2); $('callRes').textContent = JSON.stringify(j.call.response, null, 2); }
  }

  function guard(fn) { return function (ev) { ev.preventDefault(); if (busy) return; busy = true; fn(ev).catch(function (e) { showResult({ ok: false, error: String(e.message || e) }); }).then(function () { busy = false; }); }; }

  $('orderForm').addEventListener('submit', guard(function () {
    return call('order', form($('orderForm'))).then(function (j) { showResult(j); if (j.state) renderState(j.state); });
  }));
  $('fundsForm').addEventListener('submit', guard(function () {
    return call('funds', form($('fundsForm'))).then(function (j) { showResult(j); if (j.state) renderState(j.state); });
  }));
  function cancel(x) {
    if (busy) return; busy = true;
    call('cancel', { trader: x.owner, orderId: x.orderId }).then(function (j) { showResult(j); if (j.state) renderState(j.state); }).then(function () { busy = false; }, function () { busy = false; });
  }
  $('loadForm').addEventListener('submit', guard(function () {
    var box = $('load'); box.hidden = false; box.className = 'result info'; box.textContent = 'Running... (up to 12 seconds)';
    return call('load', form($('loadForm'))).then(function (j) {
      if (!j.ok) { box.className = 'result err'; box.textContent = j.error; return; }
      var m = j.load; box.className = 'result';
      box.textContent = m.ordersPerSecond + ' orders/s measured over ' + m.orders + ' orders in ' + m.seconds + ' s (' + m.accepted + ' accepted, ' + m.rejected + ' rejected, ' + m.trades + ' trades). Latency p50 ' + m.p50ms + ' ms, p99 ' + m.p99ms + ' ms. Host: ' + m.os + ', ' + m.cores + ' cores, Java ' + m.java + '. ' + m.note;
      return refresh();
    });
  }));
  $('reset').addEventListener('click', function () { call('reset', {}).then(function (j) { showResult(j); return refresh(); }); });

  var type = document.querySelector('#orderForm [name=type]');
  type.addEventListener('change', function () {
    var m = type.value === 'MARKET';
    $('priceL').hidden = m; $('protL').hidden = !m; $('tifL').hidden = m;
  });

  Array.prototype.forEach.call(document.querySelectorAll('.tabs button'), function (b) {
    b.addEventListener('click', function () {
      Array.prototype.forEach.call(document.querySelectorAll('.tabs button'), function (x) { x.classList.toggle('active', x === b); });
      ['trades', 'orders', 'source'].forEach(function (t) { $('tab-' + t).hidden = t !== b.getAttribute('data-tab'); });
      if (b.getAttribute('data-tab') === 'source' && !$('tab-source').childNodes.length) loadSource();
    });
  });
  function loadSource() {
    api('source', null, 'GET').then(function (j) {
      var p = $('tab-source'); p.textContent = '';
      p.appendChild(el('p', { class: 'small', text: 'The whole exchange is these S++ files: domain model and scenarios (opexv11.spp), the demo layer (demo.spp), application deployment (opexv11.app) and physical binding (opexv11.phy).' }));
      ['opexv11.spp', 'demo.spp', 'opexv11.app', 'opexv11.phy'].forEach(function (f) { p.appendChild(el('h3', { text: f })); p.appendChild(el('pre', { text: j[f].text })); });
    });
  }

  api('info', null, 'GET').then(function (i) { if (!i.loadTest) { $('loadBox').hidden = true; } $('env').textContent = 'Running on ' + i.os + ', ' + i.cores + ' cores, Java ' + i.javaVersion + '. ' + i.limits; });
  ensure().then(refresh).catch(function (e) { showResult({ ok: false, error: String(e.message || e) }); });
  setInterval(function () { if (!busy && !document.hidden && session) refresh(); }, 5000);
})();
