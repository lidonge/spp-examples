/* S++ AI Chat widget — PREVIEW ONLY: canned answers, no network calls. */
(function () {
  if (document.getElementById('aic-root')) return;
  var QA = [
    { q: 'What is S++?', tier: 'LOCAL MODEL', a: [
      ['S++ is a language for business software: you write the business rules and the compiler generates the rest.', [1]],
      ['It has three layers: SPP for business logic, APP for tables, adapters and placement, and PHY for the database, coordinator and environment.', [1, 2]]],
      src: [['/product/', 'Product overview'], ['/book/part-03-the-spp-language/12-layers/', 'Book ch. 12: Responsibilities of SPP, APP and PHY']] },
    { q: 'How does S++ keep balances consistent?', tier: 'LOCAL MODEL', a: [
      ['Value such as balances, stock and points changes only through transfers written with an arrow.', [1]],
      ['Every transfer debits and credits together or not at all, and debited positions carry explicit bounds.', [1, 2]],
      ['A retried transfer returns the first result instead of applying twice.', [1]]],
      src: [['/book/part-01-roles-and-services/05-quantum-services/', 'Book ch. 5: Quantum behavior and quantum services'], ['/book/part-04-consistency-and-execution/20-quantum-execution/', 'Book ch. 20: Quantum transfers, bounds and settlement']] },
    { q: 'Is S++ open source? What does Enterprise add?', tier: 'LOCAL MODEL', a: [
      ['S++ Community is open source under Apache-2.0, with the full compiler, single process, and no account needed to write, compile, test and run.', [1]],
      ['Enterprise adds distributed deployment (Seata, DTM), QService and the central quantum store.', [1, 2]]],
      src: [['/editions/', 'Editions'], ['/pricing/', 'Pricing']] },
    { q: 'How fast is order matching?', tier: 'LOCAL MODEL', a: [
      ['Order matching generated from S++ on QService (Enterprise) reached 1.56 million orders/s for one market on one matcher thread (median of 5 runs).', [1]],
      ['Hardware: AWS c8a.2xlarge, AMD EPYC 9R45 (Zen 5), 8 vCPU dedicated, JDK 25; cloud host, results vary by about 20%; fully generated code, no hand-written server code.', [1]],
      ['The matcher figures exclude network, voting and replication.', [1]]],
      src: [['/performance/', 'Performance']] },
    { q: 'How would a card payment be reversed?', tier: 'ESCALATED TO CLAUDE', a: [
      ['A reversal is the reverse transfer: the original debit and credit are undone by a new transfer in the opposite direction, not by an undo log.', [1]],
      ['For work that spans several steps, compensation can be generated automatically rather than driven by the front end.', [2]],
      ['The credit card platform models credit line and money as two separate conservation spaces, so a reversal restores both.', [3]]],
      src: [['/book/part-04-consistency-and-execution/21-recovery/', 'Book ch. 21: Rollback, inverse transactions, reversals and compensation'], ['/book/part-04-consistency-and-execution/19-transactions/', 'Book ch. 19: Transaction boundaries and failure handling'], ['/credit-card/', 'Open credit card platform']],
      note: 'The local model had low confidence on this question, so it was passed to a larger model. Same rule: answers only from site and book pages.' },
    { q: 'What GPU speedup do you get?', tier: 'CANNOT ANSWER', a: [
      ['I cannot answer that from published pages. GPU acceleration is planned and no GPU figures are published.', [1]],
      ['I only answer from the website and the book. For questions beyond that, please write to sales@servpp.com.', [2]]],
      src: [['/product/qservice/', 'QService'], ['/contact/', 'Contact']] }
  ];
  var css = document.createElement('link'); css.rel = 'stylesheet'; css.href = '/ai-chat.css'; document.head.appendChild(css);
  var root = document.createElement('div'); root.id = 'aic-root';
  root.innerHTML = '<button class="aic-fab" aria-expanded="false" aria-controls="aic-panel"><i></i>Ask S++</button>' +
    '<section class="aic-panel" id="aic-panel" role="dialog" aria-label="Ask S++ assistant"><div class="aic-head"><div><strong>Ask S++</strong><small>ANSWERS FROM SITE AND BOOK ONLY</small></div><button class="aic-close" aria-label="Close chat">&times;</button></div>' +
    '<div class="aic-banner"><b>Preview.</b> Canned example answers, no live assistant yet.</div>' +
    '<div class="aic-body" aria-live="polite"><p class="aic-msg aic-bot" style="margin-right:0">Hi. I answer questions about S++ using only this website and the book, and I cite the page behind every sentence. Pick an example:</p><div class="aic-chips"></div></div>' +
    '<div class="aic-foot"><form class="aic-input"><input type="text" disabled placeholder="Typing is disabled in the preview" aria-label="Question (disabled in preview)"><button disabled>Send</button></form><p class="aic-note">No chat history is kept beyond 7 days. Do not enter personal or confidential data.</p></div></section>';
  document.body.appendChild(root);
  var fab = root.querySelector('.aic-fab'), panel = root.querySelector('.aic-panel'), body = root.querySelector('.aic-body'), chips = root.querySelector('.aic-chips');
  function toggle(open) { panel.classList.toggle('open', open); fab.setAttribute('aria-expanded', String(open)); if (open) chips.querySelector('button') && chips.querySelector('button').focus(); else fab.focus(); }
  fab.addEventListener('click', function () { toggle(!panel.classList.contains('open')); });
  root.querySelector('.aic-close').addEventListener('click', function () { toggle(false); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && panel.classList.contains('open')) toggle(false); });
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text) n.textContent = text; return n; }
  function ask(item) {
    body.appendChild(el('p', 'aic-msg aic-user', item.q));
    var box = el('div', 'aic-msg aic-bot');
    var cls = item.tier.indexOf('ESCALATED') === 0 ? 'aic-tier esc' : item.tier === 'CANNOT ANSWER' ? 'aic-tier ref' : 'aic-tier';
    box.appendChild(el('span', cls, item.tier));
    if (item.note) { var n = el('p', '', item.note); n.style.cssText = 'font-size:11px;color:#7a4b10'; box.appendChild(n); }
    item.a.forEach(function (s) {
      var p = el('p', '', s[0] + ' ');
      s[1].forEach(function (k) { var sup = document.createElement('sup'); var a = el('a', '', '[' + k + ']'); a.href = item.src[k - 1][0]; a.title = item.src[k - 1][1]; sup.appendChild(a); p.appendChild(sup); });
      box.appendChild(p);
    });
    var src = el('div', 'aic-src');
    item.src.forEach(function (s, i) { var d = document.createElement('div'); d.appendChild(document.createTextNode('[' + (i + 1) + '] ')); var a = el('a', '', s[1]); a.href = s[0]; d.appendChild(a); src.appendChild(d); });
    box.appendChild(src); body.appendChild(box); body.scrollTop = body.scrollHeight;
  }
  QA.forEach(function (item) { var b = el('button', 'aic-chip', item.q); b.type = 'button'; b.addEventListener('click', function () { ask(item); }); chips.appendChild(b); });
})();
