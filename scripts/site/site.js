// The brand site's behaviour: the tone picker, the menu, search, copy, picture zoom and the table of contents.
const $ = (s, el = document) => el.querySelector(s), $$ = (s, el = document) => [...el.querySelectorAll(s)];
const root = document.body.dataset.root;

// tone: the four dots set data-tone on the page, as a product would, and remember it
function setTone(tone) {
  document.documentElement.dataset.tone = tone;
  try { localStorage.lwTone = tone; } catch (e) {}
  $$('.tones button').forEach(b => b.setAttribute('aria-checked', b.dataset.tone === tone));
}
$$('.tones button').forEach(b => b.onclick = () => setTone(b.dataset.tone));
setTone(document.documentElement.dataset.tone);

// menu, on narrow screens
const menu = open => { document.body.classList.toggle('nav-open', open); $('.menu').setAttribute('aria-expanded', document.body.classList.contains('nav-open')); };
$('.menu').onclick = () => menu();
$('.scrim').onclick = () => menu(false);

// copy
let toastTimer;
function toast(text) {
  const el = $('#toast');
  el.textContent = text; el.classList.add('on');
  clearTimeout(toastTimer); toastTimer = setTimeout(() => el.classList.remove('on'), 1600);
}
const copy = text => navigator.clipboard.writeText(text).then(() => toast('Copied ' + (text.length > 44 ? text.slice(0, 42) + '…' : text)), () => toast('Could not copy'));
document.addEventListener('click', e => { const el = e.target.closest('[data-copy]'); if (el) copy(el.dataset.copy); });
$$('.code').forEach(box => {
  const b = document.createElement('button');
  b.textContent = 'copy'; b.onclick = () => copy($('pre', box).innerText);
  box.append(b);
});

// zoom: a picture opens large, a click closes it
const zoom = $('#zoom');
document.addEventListener('click', e => {
  const link = e.target.closest('a.zoom'), img = link ? $('img', link) : e.target.closest('.prose img');
  if (!img || e.metaKey || e.ctrlKey) return;
  e.preventDefault();
  $('img', zoom).src = link ? link.href : img.src; $('img', zoom).alt = img.alt;
  zoom.showModal();
});
zoom.onclick = () => zoom.close();

// search: every word typed must be in the title or the place
const search = $('#search'), input = $('input', search), list = $('ul', search);
function results() {
  const words = input.value.toLowerCase().split(/\s+/).filter(Boolean);
  const found = (window.SEARCH || []).filter(([title, where]) => words.every(w => (title + ' ' + where).toLowerCase().includes(w)))
    .sort((a, b) => !a[0].toLowerCase().startsWith(words[0] || '') - !b[0].toLowerCase().startsWith(words[0] || '') || a[2].includes('#') - b[2].includes('#'));
  list.replaceChildren(...found.slice(0, 40).map(([title, where, url], n) => {
    const li = document.createElement('li'), a = document.createElement('a'), small = document.createElement('small');
    a.href = root + url; a.textContent = title; small.textContent = where;
    a.append(small); li.append(a); li.className = n ? '' : 'on';
    return li;
  }));
}
function openSearch() { input.value = ''; results(); search.showModal(); input.focus(); }
$('.find').onclick = openSearch;
input.oninput = results;
search.onclick = e => { if (e.target === search) search.close(); };
input.onkeydown = e => {
  const on = $('li.on', list);
  if (e.key === 'Enter' && on) location.href = $('a', on).href;
  if (e.key !== 'ArrowDown' && e.key !== 'ArrowUp' || !on) return;
  e.preventDefault();
  const next = e.key === 'ArrowDown' ? on.nextElementSibling : on.previousElementSibling;
  if (next) { on.className = ''; next.className = 'on'; next.scrollIntoView({block: 'nearest'}); }
};
document.addEventListener('keydown', e => {
  const typing = /INPUT|TEXTAREA/.test(document.activeElement.tagName);
  if ((e.key === 'k' && (e.metaKey || e.ctrlKey)) || (e.key === '/' && !typing)) { e.preventDefault(); if (!search.open) openSearch(); }
});

// cards: the light of the hover follows the pointer (site.css reads --mx and --my)
document.addEventListener('pointermove', e => {
  const card = e.target.closest?.('.card');
  if (!card) return;
  const box = card.getBoundingClientRect();
  card.style.setProperty('--mx', e.clientX - box.left + 'px');
  card.style.setProperty('--my', e.clientY - box.top + 'px');
});

// the table of contents follows the reading position
const tocLinks = $$('.toc a[href^="#"]');
if (tocLinks.length) {
  const seen = new IntersectionObserver(entries => entries.forEach(entry => {
    if (!entry.isIntersecting) return;
    tocLinks.forEach(a => a.classList.toggle('on', a.hash === '#' + entry.target.id));
  }), {rootMargin: '-80px 0px -70% 0px'});
  tocLinks.forEach(a => { const h = document.getElementById(a.hash.slice(1)); if (h) seen.observe(h); });
}
