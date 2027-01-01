/* Small laboratories: put a syllable together, write with the signs, say any text, keep the sounds for later. */
import {$, esc, root, say, arm} from './app.js';
import {loadSigns, svg, write} from './signs.js';
import {INITIALS, VOWELS, DIPHTHONGS, FINALS, SYLLABLES, syllabify, ipa, plan} from './voice/phonetics.js';
const SET = new Set(SYLLABLES); let words = null; const meaning = async w => (words ||= await fetch(root + 'data/words-es.json').then(r => r.json()).catch(() => ({})))[w];

/* syllables */
for (const lab of document.querySelectorAll('[data-lab=syllable]')) {
  const S = {c: 'h', g: 'j', v: 'a', f: ''}, box = $('.lab-in', lab), id = 'ls' + Math.random().toString(36).slice(2, 6), set = (k, t, L, ink) => `<fieldset><legend>${t}</legend>${L.map(x => `<label><input type="radio" name="${id}${k}" value="${x}" data-k="${k}"><span><b class="k ${ink}">${x || '–'}</b></span></label>`).join('')}</fieldset>`;
  box.innerHTML = set('c', 'Consonante', INITIALS, 'c') + set('g', 'Después', ['', 'j', 'w'], 'c') + set('v', 'Vocal', [...VOWELS, ...DIPHTHONGS], 'v') + set('f', 'Final', ['', ...FINALS], 'c') + '<div class="made" aria-live="polite"></div>';
  const can = o => SET.has(o.c + o.g + o.v + o.f), draw = async (speak) => {
    if (!can(S)) { for (const k of ['f', 'g']) { if (can({...S, [k]: ''})) { S[k] = ''; break; } } if (!can(S)) { S.g = ''; S.f = ''; } if (!can(S)) S.v = 'a'; }
    for (const i of box.querySelectorAll('input')) { const k = i.dataset.k; i.checked = S[k] === i.value; const t = {...S, [k]: i.value}; i.closest('label').classList.toggle('off', k === 'c' ? false : !can(t) && !(k === 'v' && (can({...t, f: ''}) || can({...t, g: '', f: ''})))); i.disabled = k !== 'c' && k !== 'v' && !can(t); }
    const s = S.c + S.g + S.v + S.f, m = await meaning(s); await loadSigns(root); $('.made', box).innerHTML = `<button type="button" class="bigsign" data-say="${s}" data-quiet aria-label="Escuchar ${s}">${svg(s)}</button><p><span class="k big"><i class="c">${S.c}${S.g}</i><i class="v">${S.v}</i><i class="c">${S.f}</i></span> <span class="ipa">/${ipa(s)}/</span><br>${m ? `Es una palabra: <b>${esc(m)}</b>.` : 'Puede ser una palabra, pero hoy no lo es.'}</p>`; if (speak) say(s, {quiet: true});
  };
  box.addEventListener('change', e => { S[e.target.dataset.k] = e.target.value; draw(true); }); draw();
}

/* signs */
for (const lab of document.querySelectorAll('[data-lab=signs]')) {
  const i = $('input', lab), o = $('.paperline', lab), draw = async () => { await loadSigns(root); const t = i.value.trim(); const s = t && svg(t); lab.dataset.ok = s ? 1 : ''; for (const b of lab.querySelectorAll('button')) b.disabled = !s; if (s) { o.innerHTML = s; return; } if (!t) { o.innerHTML = ''; return; } const bad = t.match(/[^\s.,?!:;«»()…-]+/g)?.find(w => !svg(w)); o.innerHTML = `<p class="state bad">${bad ? `«${esc(bad)}» no puede ser una palabra de Kaisu. ${why(bad)}` : 'Hay un signo que esta escritura no tiene.'}</p>`; };
  i.addEventListener('input', draw); draw(); lab.addEventListener('click', e => { const a = e.target.closest('[data-act]')?.dataset.act; if (!a) return; if (a === 'say') say(i.value, {from: e.target}); if (a === 'write') write($('svg', o), {pace: .8}); if (a === 'svg') save($('svg', o), i.value); });
}
export function why(w) {
  const t = w.toLowerCase(), odd = [...new Set(t.match(/[^ptkbdgmnljwhcsieaou-]/g) || [])]; if (odd.length) return `Kaisu no usa ${odd.map(x => `«${esc(x)}»`).join(', ')}.`; if (/^[ieaou]/.test(t)) return 'Ninguna palabra empieza por vocal.'; if (/^s/.test(t)) return 'La s solo va dentro de una palabra.'; if (/ji|wu/.test(t)) return 'No existen «ji» ni «wu».'; const s = syllabify(t); if (!s) return 'Las sílabas son consonante + vocal, y solo terminan en n, l o k.'; const j = s.slice(1).find(x => x[0] !== 's'); if (j) return `Solo la s une sílabas: aquí hay ${s.length} palabras, «${s.map(esc).join(' ')}».`; return `La sílaba «${esc(s.find(x => !SET.has(x)) || t)}» no existe.`;
}
function save(el, name) { const c = el.cloneNode(true), P = {c: '#17255A', v: '#D4411E', m: '#17255A'}; for (const p of c.children) { const k = p.getAttribute('class'); p.removeAttribute('class'); if (p.tagName === 'rect') p.setAttribute('fill', P.m); else { p.setAttribute('fill', 'none'); p.setAttribute('stroke', P[k]); p.setAttribute('stroke-width', 1); p.setAttribute('stroke-linecap', 'round'); p.setAttribute('stroke-linejoin', 'round'); } } c.setAttribute('xmlns', 'http://www.w3.org/2000/svg'); c.removeAttribute('style'); c.removeAttribute('class'); const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([c.outerHTML], {type: 'image/svg+xml'})); a.download = (name.replace(/[^\w]+/g, '-').replace(/^-|-$/g, '') || 'kaisu') + '.svg'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5e3); }

/* say anything */
for (const lab of document.querySelectorAll('[data-lab=say]')) { const t = $('textarea', lab), o = $('.out', lab); $('button', lab).addEventListener('click', e => { const p = plan(t.value); o.innerHTML = p.unknown.length ? `<p class="state bad">${p.unknown.map(w => `<b>${esc(w)}</b>: ${/\d/.test(w) ? 'escribe los números con palabras.' : why(w)}`).join('<br>')}</p>` : ''; if (p.groups.length) say(t.value, {from: e.target}); }); }

/* sounds without a connection */
const off = $('[data-offline]'); if (off) {
  const out = off.nextElementSibling, list = async () => Object.keys((await fetch(root + 'audio/index.json').then(r => r.json())).files).map(k => new URL(`${root}audio/${k}.mp3`, location).href);
  if (!('caches' in window)) { off.disabled = true; out.textContent = 'Este navegador no permite guardarlos.'; } else { (async () => { const c = await caches.open('kaisu-audio-1'), L = await list(), n = (await Promise.all(L.map(u => c.match(u)))).filter(Boolean).length; if (n === L.length) { off.disabled = true; out.textContent = 'Ya están guardados.'; } })().catch(() => { /* shown when pressed */ });
    off.addEventListener('click', async () => { off.disabled = true; try { const c = await caches.open('kaisu-audio-1'), L = await list(), q = [...L]; let n = 0; await Promise.all([...Array(4)].map(async () => { while (q.length) { const u = q.pop(); if (!await c.match(u)) { const r = await fetch(u); if (!r.ok) throw new Error(r.status); await c.put(u, r); } out.textContent = `Guardando: ${++n} de ${L.length}`; } })); out.textContent = 'Listo. Todos los sonidos están guardados.'; } catch { off.disabled = false; out.textContent = 'No se pudo completar la descarga. Comprueba la conexión y vuelve a intentarlo.'; } }); } }
arm();
