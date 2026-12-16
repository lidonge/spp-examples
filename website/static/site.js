const toggle = document.querySelector('.menu-toggle');
const nav = document.querySelector('.topbar nav');
if (toggle && nav) {
  toggle.addEventListener('click', () => {
    const open = nav.classList.toggle('open');
    toggle.setAttribute('aria-expanded', String(open));
    toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
  });
  nav.addEventListener('click', event => {
    if (event.target.closest('a')) {
      nav.classList.remove('open');
      toggle.setAttribute('aria-expanded', 'false');
      toggle.setAttribute('aria-label', 'Open menu');
    }
  });
}
const year = document.querySelector('#year');
if (year) year.textContent = String(new Date().getFullYear());
/* [preview] AI Chat widget loader: remove when the preview PR is closed */
(function () { var s = document.createElement('script'); s.src = '/ai-chat.js'; s.defer = true; document.head.appendChild(s); })();
