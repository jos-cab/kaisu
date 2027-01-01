/* The first page: the name is written stroke by stroke, and the sentence changes with the two inks. */
import {$, esc, root, say} from './app.js';
import {loadSigns, svg, write} from './signs.js';
const big = $('.wordmark svg'); if (big) write(big, {pace: 1.1}); $('.wordmark')?.addEventListener('click', () => write($('.wordmark svg'), {pace: 1.1}));
const f = $('[data-mix]'); if (f) {
  const T = JSON.parse($('script', f).textContent); f.addEventListener('submit', e => e.preventDefault());
  f.addEventListener('change', async () => { const p = f.elements.p.value, t = f.elements.t.value, w = p + t, line = w + ' wal man.'; await loadSigns(root); $('.sg', f).innerHTML = svg(line); $('.first', f).innerHTML = `<span class="k ink"><i class="c">${esc(p)}</i><i class="v">${esc(t)}</i></span>`; $('.tr', f).textContent = T[w]; const b = $('.play', f); b.dataset.say = line; say(line, {from: b, quiet: true}); });
}
