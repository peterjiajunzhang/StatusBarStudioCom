const menuToggle = document.querySelector('.menu-toggle');
const siteNav = document.querySelector('#site-nav');
function closeMenu() {
  if (!menuToggle || !siteNav) return;
  menuToggle.setAttribute('aria-expanded', 'false');
  siteNav.classList.remove('is-open');
  menuToggle.textContent = 'Menu';
}
if (menuToggle && siteNav) {
  menuToggle.addEventListener('click', () => {
    const open = menuToggle.getAttribute('aria-expanded') !== 'true';
    menuToggle.setAttribute('aria-expanded', String(open));
    siteNav.classList.toggle('is-open', open);
    menuToggle.textContent = open ? 'Close' : 'Menu';
  });
  siteNav.addEventListener('click', event => {
    if (event.target.closest('a')) closeMenu();
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && menuToggle.getAttribute('aria-expanded') === 'true') {
      closeMenu();
      menuToggle.focus();
    }
  });
}

const tabs = [...document.querySelectorAll('[role="tab"]')];
if (tabs.length) {
  document.querySelector('.tour-tabs').hidden = false;
  function selectTab(tab) {
    tabs.forEach(item => {
      const selected = item === tab;
      item.setAttribute('aria-selected', String(selected));
      item.tabIndex = selected ? 0 : -1;
      document.getElementById(item.getAttribute('aria-controls')).hidden = !selected;
    });
  }
  tabs.forEach((tab, index) => {
    tab.addEventListener('click', () => selectTab(tab));
    tab.addEventListener('keydown', event => {
      let next;
      if (event.key === 'ArrowRight') next = (index + 1) % tabs.length;
      if (event.key === 'ArrowLeft') next = (index + tabs.length - 1) % tabs.length;
      if (event.key === 'Home') next = 0;
      if (event.key === 'End') next = tabs.length - 1;
      if (next !== undefined) {
        event.preventDefault();
        selectTab(tabs[next]);
        tabs[next].focus();
      }
    });
  });
  selectTab(tabs[0]);
}
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
document.querySelectorAll('.gallery-controls').forEach(control => { control.hidden = false; });
document.querySelectorAll('[data-gallery]').forEach(button => {
  button.addEventListener('click', () => {
    const gallery = document.getElementById(button.dataset.gallery);
    gallery.scrollBy({ left: Number(button.dataset.direction) * gallery.clientWidth * .85,
      behavior: reducedMotion.matches ? 'instant' : 'smooth' });
  });
});
// No analytics, cookies, storage, remote scripts, or automatic video playback.
const year = document.querySelector('#year');
if (year) year.textContent = new Date().getFullYear();
