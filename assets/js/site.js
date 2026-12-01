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
const researchGroup = document.querySelector('.nav-group-research');
const researchLink = researchGroup?.querySelector('.nav-parent-link');
const researchMenuKey = 'sapienzalab-research-menu';
researchLink?.addEventListener('click', event => {
  if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  researchGroup.open = true;
  try {
    sessionStorage.setItem(researchMenuKey, new URL(researchLink.href).pathname);
  } catch (_) { /* Navigation still works if browser storage is unavailable. */ }
});
try {
  if (researchGroup && sessionStorage.getItem(researchMenuKey) === location.pathname) {
    sessionStorage.removeItem(researchMenuKey);
    researchGroup.open = true;
    if (window.matchMedia('(max-width: 1200px)').matches) {
      toggle?.setAttribute('aria-expanded', 'true');
      nav?.classList.add('is-open');
    }
  }
} catch (_) { /* Keep the native link and disclosure available. */ }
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

const heroVideo = document.querySelector('.hero-video');
const heroVideoToggle = document.querySelector('.hero-video-toggle');
if (heroVideo && heroVideoToggle) {
  const clips = JSON.parse(heroVideo.dataset.clips || '[]');
  if (clips.length > 1) {
    const storageKey = 'sapienzalab-last-home-video';
    let previous = null;
    try { previous = localStorage.getItem(storageKey); } catch (_) { /* Selection still works without browser storage. */ }
    const alternatives = clips.filter(clip => clip.src !== previous);
    const choices = alternatives.length ? alternatives : clips;
    const selected = choices[Math.floor(Math.random() * choices.length)];
    const poster = document.querySelector('.hero-poster');
    if (poster) {
      poster.src = selected.poster;
      poster.alt = selected.poster_alt;
    }
    heroVideo.poster = selected.poster;
    heroVideo.querySelector('source').src = selected.src;
    heroVideo.load();
    try { localStorage.setItem(storageKey, selected.src); } catch (_) { /* Storage is optional. */ }
  }
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  let manuallyPaused = false;
  const updateVideoControl = () => {
    const paused = heroVideo.paused;
    heroVideoToggle.dataset.paused = String(paused);
    heroVideoToggle.setAttribute('aria-label', paused ? 'Play background video' : 'Pause background video');
  };
  const syncVideoPlayback = () => {
    heroVideo.muted = true;
    heroVideo.hidden = reducedMotion.matches;
    heroVideoToggle.hidden = reducedMotion.matches;
    if (reducedMotion.matches || manuallyPaused || document.hidden) {
      heroVideo.pause();
    } else {
      heroVideo.autoplay = true;
      heroVideo.play().catch(updateVideoControl);
    }
    updateVideoControl();
  };
  heroVideo.addEventListener('playing', updateVideoControl);
  heroVideo.addEventListener('pause', updateVideoControl);
  heroVideo.addEventListener('error', () => {
    heroVideo.hidden = true;
    heroVideoToggle.hidden = true;
  });
  heroVideoToggle.addEventListener('click', () => {
    manuallyPaused = !heroVideo.paused;
    syncVideoPlayback();
  });
  reducedMotion.addEventListener('change', syncVideoPlayback);
  document.addEventListener('visibilitychange', syncVideoPlayback);
  syncVideoPlayback();
}
