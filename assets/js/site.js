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
  const updateIndicator = () => {
    const indicator = group.querySelector('.nav-indicator');
    if (indicator) indicator.textContent = group.open ? '−' : '+';
  };
  updateIndicator();
  group.addEventListener('toggle', () => {
    updateIndicator();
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
const navigationLinks = [...document.querySelectorAll('.primary-nav a')];
const normalizedPath = path => path.replace(/\/$/, '') || '/';
const updateActiveNavigation = () => {
  const currentUrl = new URL(location.href);
  const matchesPage = url => url.origin === currentUrl.origin &&
    normalizedPath(url.pathname) === normalizedPath(currentUrl.pathname);
  const matchingHashLink = navigationLinks.find(link => {
    const url = new URL(link.href);
    return matchesPage(url) && url.hash && url.hash === currentUrl.hash;
  });
  navigationLinks.forEach(link => {
    const url = new URL(link.href);
    const active = matchesPage(url) && (url.hash ? url.hash === currentUrl.hash : !matchingHashLink);
    if (active) link.setAttribute('aria-current', url.hash ? 'location' : 'page');
    else link.removeAttribute('aria-current');
  });
};
updateActiveNavigation();
window.addEventListener('hashchange', updateActiveNavigation);
