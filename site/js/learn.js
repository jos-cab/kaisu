/* The course: exercises and progress. Progress stays in this browser. */
import {$, esc, root, say, saved, arm, lang} from './app.js';
import {loadSigns, svg} from './signs.js';
import './labs.js';
const ROUND = 6, mix = a => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const done = new Set(saved.get('lessons', [])), here = location.pathname.split('/').filter(Boolean).pop();
const paint = () => { for (const a of document.querySelectorAll('[data-lesson]')) { const d = done.has(a.dataset.lesson); a.classList.toggle('done', d); if (d && !a.querySelector('.sr')) a.insertAdjacentHTML('beforeend', '<span class="sr"> (hecha)</span>'); } const p = $('.progress'), n = document.querySelectorAll('.course [data-lesson]').length; if (p && done.size) { p.hidden = false; p.innerHTML = `Llevas <b>${done.size}</b> de ${n} lecciones. ${done.size < n ? '' : 'Terminaste el curso.'} <button type="button" class="btn small">Empezar de nuevo</button>`; $('button', p).onclick = () => { done.clear(); saved.set('lessons', []); document.querySelectorAll('.done').forEach(x => { x.classList.remove('done'); x.querySelector('.sr')?.remove(); }); p.hidden = true; }; } };
const finish = () => { if ($('.p-lesson') && !done.has(here)) { done.add(here); saved.set('lessons', [...done]); paint(); } };
paint(); const end = $('.acts.end'); if (end && !$('.quiz')) new IntersectionObserver((e, o) => { if (e.some(x => x.isIntersecting)) { o.disconnect(); finish(); } }).observe(end); end?.querySelector('[rel=next]')?.addEventListener('click', finish);

for (const box of document.querySelectorAll('.quiz')) {
  const pool = JSON.parse($('script', box).textContent), stage = document.createElement('div'); stage.className = 'stage'; box.append(stage); let L, i, right;
  const start = () => { L = mix(pool).slice(0, ROUND); i = right = 0; stage.innerHTML = `<p>${Math.min(ROUND, pool.length)} preguntas. Puedes repetirlas: cambian cada vez.</p><button type="button" class="btn main">Practicar</button>`; $('button', stage).onclick = () => ask(true); };
  const last = () => { finish(); stage.innerHTML = `<p class="score" tabindex="-1"><b>${right} de ${L.length}</b> ${right === L.length ? 'Todas bien.' : right >= L.length / 2 ? 'Vas bien.' : 'Repasa la lección y vuelve a probar.'}</p><button type="button" class="btn">Otra ronda</button>`; $('button', stage).onclick = () => { L = mix(pool).slice(0, ROUND); i = right = 0; ask(true); }; $('.score', stage).focus(); };
  const verdict = (ok, q, extra = '') => { if (ok) right++; const v = $('.verdict', stage); v.innerHTML = `<p class="badge ${ok ? 'ok' : 'none'}">${ok ? 'Bien' : 'No es eso'}</p>${ok ? '' : `<p>Es: <b${q.lang === 'k' || q.k === 'order' ? ' class="k" lang="art-x-kaisu"' : ''}>${esc(q.a)}</b></p>`}${extra ? `<p>${extra}</p>` : ''}<button type="button" class="btn next">${i + 1 < L.length ? 'Siguiente' : 'Ver el resultado'}</button>`; const b = $('button', v); b.onclick = () => { i++; i < L.length ? ask() : last(); }; b.focus({preventScroll: true}); b.scrollIntoView({block: 'nearest'}); };
  const head = q => `<p class="n"><span class="sr">Pregunta </span>${i + 1} / ${L.length}</p><p class="q" tabindex="-1">${esc(q.q)}</p>`;
  async function ask() {
    const q = L[i];
    if (q.k === 'choose') {
      const O = q.fix ? [...[q.a, ...q.o]].sort() : mix([q.a, ...q.o]), k = q.lang === 'k'; if (q.sign) await loadSigns(root);
      stage.innerHTML = head(q) + `<div class="prompt">${q.sign ? svg(q.sign) : ''}${q.say ? `<button type="button" class="play" data-say="${esc(q.say)}" data-quiet aria-label="Escuchar"></button>` : ''}${q.show ? `<span class="k big" lang="art-x-kaisu">${esc(q.say)}</span>` : ''}</div><div class="options">${O.map((x, n) => `<button type="button" class="opt" data-n="${n}"><span${k ? ' class="k" lang="art-x-kaisu"' : ''}>${esc(x)}</span></button>`).join('')}</div><div class="verdict" role="status"></div>`;
      if (q.say && !q.show && q.q === '¿Qué oyes?') say(q.say, {quiet: true, from: $('.play', stage)});
      $('.options', stage).onclick = e => { const b = e.target.closest('.opt'); if (!b || b.disabled) return; const ok = O[b.dataset.n] === q.a; for (const x of stage.querySelectorAll('.opt')) { x.disabled = true; if (O[x.dataset.n] === q.a) x.classList.add('yes'); } if (!ok) b.classList.add('no'); if (k && !q.sign) say(q.a, {quiet: true}); else if (q.sign) say(q.sign, {quiet: true}); verdict(ok, q, q.after || ''); arm(stage); };
    } else {
      const W = q.a.split(' '), low = W.map(w => w); let M = mix(low.map((w, n) => ({w, n}))); for (let t = 0; t < 9 && M.every((m, n) => m.w === W[n]); t++) M = mix(M); const put = [];
      stage.innerHTML = head(q) + `<p class="line" aria-live="polite" aria-label="Tu oración"></p><div class="bank"></div><div class="acts"><button type="button" class="btn small" data-do="check" disabled>Comprobar</button><button type="button" class="btn small" data-do="undo" disabled>Quitar la última</button></div><div class="verdict" role="status"></div>`;
      const line = $('.line', stage), bank = $('.bank', stage), chk = $('[data-do=check]', stage), un = $('[data-do=undo]', stage), draw = () => { line.innerHTML = put.map(m => `<span class="k" lang="art-x-kaisu">${esc(m.w)}</span>`).join(' ') || '<span class="hint">Toca las palabras en orden</span>'; bank.innerHTML = M.map((m, n) => `<button type="button" class="opt k" lang="art-x-kaisu" data-n="${n}"${put.includes(m) ? ' disabled' : ''}>${esc(m.w)}</button>`).join(''); chk.disabled = put.length !== M.length; un.disabled = !put.length; };
      draw(); bank.onclick = e => { const b = e.target.closest('.opt'); if (!b || b.disabled) return; put.push(M[b.dataset.n]); const n = +b.dataset.n; draw(); (bank.querySelectorAll('.opt')[n + 1]?.disabled === false ? bank.querySelectorAll('.opt')[n + 1] : bank.querySelector('.opt:not([disabled])') || chk).focus(); }; un.onclick = () => { put.pop(); draw(); };
      chk.onclick = () => { const ok = put.map(m => m.w).join(' ') === q.a; chk.disabled = un.disabled = true; bank.querySelectorAll('.opt').forEach(b => { b.disabled = true; }); say(q.a, {quiet: true}); verdict(ok, q, ok ? '' : 'Puede haber otra forma correcta de decirlo: esta es la del manual.'); };
    }
    if (i || arguments[0]) $('.q', stage).focus({preventScroll: true});
  }
  start();
}
