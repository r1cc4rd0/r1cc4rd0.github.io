const toggle = document.querySelector('.menu-toggle');
const nav = document.querySelector('.primary-nav');
toggle?.addEventListener('click', () => {
  const open = toggle.getAttribute('aria-expanded') !== 'true';
  toggle.setAttribute('aria-expanded', String(open));
  nav.classList.toggle('is-open', open);
});
document.addEventListener('keydown', event => {
  if (event.key !== 'Escape') return;
  document.querySelectorAll('.nav-group[open]').forEach(group => group.open = false);
  if (toggle?.getAttribute('aria-expanded') === 'true') {
    toggle.setAttribute('aria-expanded', 'false');
    nav.classList.remove('is-open');
    toggle.focus();
  }
});
document.querySelectorAll('.nav-group').forEach(group => {
  group.addEventListener('toggle', () => {
    if (group.open) document.querySelectorAll('.nav-group').forEach(other => {
      if (other !== group) other.open = false;
    });
  });
});
document.addEventListener('click', event => {
  if (!event.target.closest('.nav-group')) {
    document.querySelectorAll('.nav-group[open]').forEach(group => group.open = false);
  }
});
const currentPath = location.pathname.replace(/\/$/, '') || '/';
document.querySelectorAll('.primary-nav a').forEach(link => {
  const path = new URL(link.href).pathname.replace(/\/$/, '') || '/';
  if (path === currentPath) link.setAttribute('aria-current', 'page');
});
