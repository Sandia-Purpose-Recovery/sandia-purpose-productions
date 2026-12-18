(() => {
  const menu = document.querySelector('.menu-toggle');
  const nav = document.querySelector('#main-nav');
  const mobile = matchMedia('(max-width: 45rem)');
  function setMenu(open) {
    menu.setAttribute('aria-expanded', String(open));
    nav.hidden = mobile.matches && !open;
  }
  function syncMenu() { menu.hidden = !mobile.matches; setMenu(false); }
  menu.addEventListener('click', () => setMenu(menu.getAttribute('aria-expanded') !== 'true'));
  nav.addEventListener('click', event => { if (event.target.closest('a')) setMenu(false); });
  nav.addEventListener('keydown', event => {
    if (event.key === 'Escape' && mobile.matches) { setMenu(false); menu.focus(); }
  });
  mobile.addEventListener('change', syncMenu);
  syncMenu();

  const reelFrame = document.querySelector('[data-reel-src]');
  const reelSource = reelFrame.dataset.reelSrc.trim();
  const reel = document.querySelector('#showreel');
  const placeholder = document.querySelector('#reel-placeholder');
  const poster = document.querySelector('#reel-poster');
  if (reelSource) {
    reel.addEventListener('error', () => {
      reel.hidden = true;
      poster.hidden = false;
      placeholder.textContent = 'Reel unavailable';
      placeholder.hidden = false;
    });
    reel.src = reelSource;
    reel.hidden = false;
    poster.hidden = true;
    placeholder.hidden = true;
  }

  const dialog = document.querySelector('#film-dialog');
  const film = document.querySelector('#selected-film');
  const title = document.querySelector('#film-title');
  const note = document.querySelector('#film-note');
  const direct = document.querySelector('#film-direct');
  const error = document.querySelector('#film-error');
  let trigger;
  if (typeof dialog.showModal !== 'function') return;
  document.querySelectorAll('[data-film]').forEach(link => {
    link.addEventListener('click', event => {
      event.preventDefault();
      trigger = link;
      title.textContent = link.dataset.title;
      note.textContent = link.dataset.note;
      direct.href = link.href;
      error.hidden = true;
      film.poster = `assets/productions/${link.dataset.film}.jpg`;
      film.src = link.href;
      reel.pause();
      dialog.showModal();
      document.body.classList.add('modal-open');
      film.play().catch(() => {});
    });
  });
  dialog.querySelector('.dialog-close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => {
    if (event.target !== dialog) return;
    const box = dialog.getBoundingClientRect();
    if (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom) dialog.close();
  });
  dialog.addEventListener('close', () => {
    film.pause();
    film.removeAttribute('src');
    film.load();
    document.body.classList.remove('modal-open');
    trigger?.focus({ preventScroll: true });
  });
  film.addEventListener('error', () => { if (film.hasAttribute('src')) error.hidden = false; });
})();
