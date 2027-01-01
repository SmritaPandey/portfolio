// The cabinet: pick an object up to read its story, and look into each niche as the pointer moves.
const root = document.documentElement;
if (new URLSearchParams(location.search).has('drafts')) root.classList.add('drafts');

const panel = document.querySelector('.panel');
const niches = [...document.querySelectorAll('.niche')];
const sheet = matchMedia('(max-width: 1100px)');
let held = null;

function hold(id, focus = true) {
  const story = id && document.getElementById(id);
  if (!story || !story.classList.contains('story')) return letGo(false);
  document.querySelector('.story.open')?.classList.remove('open');
  story.classList.add('open');
  panel.classList.add('holding');
  held = id;
  niches.forEach((n) => (n.dataset.id === id ? n.setAttribute('aria-current', 'true') : n.removeAttribute('aria-current')));
  document.body.style.overflow = sheet.matches ? 'hidden' : '';
  if (focus) story.focus({ preventScroll: true });
}
function letGo(focus = true) {
  const was = held; held = null;
  document.querySelector('.story.open')?.classList.remove('open');
  panel.classList.remove('holding');
  document.body.style.overflow = '';
  niches.forEach((n) => n.removeAttribute('aria-current'));
  if (focus && was) niches.find((n) => n.dataset.id === was)?.focus({ preventScroll: true });
}
const plain = () => location.pathname + location.search;

document.querySelector('.shelf').addEventListener('click', (e) => {
  const n = e.target.closest('.niche'); if (!n) return;
  e.preventDefault();
  if (held === n.dataset.id) { history.pushState(null, '', plain()); letGo(); return; }
  history.pushState(null, '', `#${n.dataset.id}`); hold(n.dataset.id);
});
panel.addEventListener('click', (e) => {
  const link = e.target.closest('a[href^="#"]');
  if (link) { letGo(false); return; }
  if (e.target.closest('[data-back]')) { history.pushState(null, '', plain()); letGo(); }
});
document.addEventListener('click', (e) => { if (held && sheet.matches && !e.target.closest('.stories') && !e.target.closest('.niche')) { history.pushState(null, '', plain()); letGo(); } });
document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && held) { history.pushState(null, '', plain()); letGo(); } });
addEventListener('popstate', () => hold(location.hash.slice(1), false));
if (location.hash) { hold(location.hash.slice(1), false); if (held) { history.scrollRestoration = 'manual'; requestAnimationFrame(() => scrollTo({ top: 0, behavior: 'instant' })); } }

// Each niche was rendered from nine positions behind the same opening, so moving
// between them looks like moving your head in front of a real shelf.
const FRAMES = 9;
if (matchMedia('(hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)').matches && !navigator.connection?.saveData) {
  const views = []; let px = null; let running = false;
  const draw = (w) => {
    const f = (w.at + 1) / 2 * (FRAMES - 1); const a = Math.floor(f); const k = f - a; const g = w.ctx;
    g.globalAlpha = 1; g.drawImage(w.img, a * w.w, 0, w.w, w.h, 0, 0, w.w, w.h);
    if (k > 0.02 && a + 1 < FRAMES) { g.globalAlpha = k; g.drawImage(w.img, (a + 1) * w.w, 0, w.w, w.h, 0, 0, w.w, w.h); }
  };
  const tick = () => {
    let busy = false;
    for (const w of views) {
      let to = 0;
      if (px !== null) { const b = w.el.getBoundingClientRect(); to = Math.max(-1, Math.min(1, (px - b.left - b.width / 2) / (innerWidth * 0.42))); to = Math.round((to + 1) / 2 * (FRAMES - 1)) / (FRAMES - 1) * 2 - 1; }
      const gap = to - w.at;
      if (Math.abs(gap) > 0.004) { w.at += gap * 0.14; busy = true; draw(w); } else if (gap) { w.at = to; draw(w); }
    }
    running = busy; if (busy) requestAnimationFrame(tick);
  };
  const wake = () => { if (!running) { running = true; requestAnimationFrame(tick); } };
  const load = async () => {
    for (const el of niches) {
      const img = new Image(); img.src = `/assets/niches/${el.dataset.id}-f.webp`;
      try { await img.decode(); } catch { continue; }
      const c = document.createElement('canvas'); c.width = img.width / FRAMES; c.height = img.height; c.setAttribute('aria-hidden', 'true');
      const w = { el, img, w: c.width, h: c.height, at: 0, ctx: c.getContext('2d') };
      draw(w); el.querySelector('.hole').append(c); c.classList.add('on'); views.push(w); wake();
    }
  };
  if (document.readyState === 'complete') setTimeout(load, 300); else addEventListener('load', () => setTimeout(load, 300));
  addEventListener('pointermove', (e) => { px = e.clientX; wake(); }, { passive: true });
  document.addEventListener('pointerleave', () => { px = null; wake(); });
}
