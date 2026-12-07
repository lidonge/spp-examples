(function () {
  var steps = Array.prototype.slice.call(document.querySelectorAll('article.step'));
  var nav = document.getElementById('nav');
  document.documentElement.classList.remove('nojs');
  steps.forEach(function (s) {
    var a = document.createElement('a');
    a.href = '#' + s.id; a.textContent = s.getAttribute('data-title'); a.setAttribute('data-id', s.id);
    nav.appendChild(a);
  });
  var sep = document.createElement('div'); sep.className = 'sep'; nav.appendChild(sep);
  var c = document.createElement('a'); c.href = 'app/'; c.textContent = 'Open the trading client'; nav.appendChild(c);
  function show() {
    var id = (location.hash || '').slice(1);
    if (!steps.some(function (s) { return s.id === id; })) id = steps[0].id;
    steps.forEach(function (s) { s.classList.toggle('active', s.id === id); });
    Array.prototype.forEach.call(nav.querySelectorAll('a[data-id]'), function (a) { a.classList.toggle('active', a.getAttribute('data-id') === id); });
    window.scrollTo(0, 0);
  }
  window.addEventListener('hashchange', show);
  show();
})();
