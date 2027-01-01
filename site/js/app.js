/* What every page has: theme, menu, and the voice. Anything with data-say is a control that says it; the dock shows the words being said. */
import * as V from './voice/voice.js';
import {syllabify} from './voice/phonetics.js';
import {loadSigns, svg} from './signs.js';
export const root = document.documentElement.dataset.root || './', lang = document.documentElement.lang;
const ES = lang === 'es', $ = (s, e = document) => e.querySelector(s), esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
export {$, esc};
V.setBase(root + 'audio/');
export const saved = {get: (k, d = null) => { try { const v = localStorage.getItem('kaisu.' + k); return v === null ? d : JSON.parse(v); } catch { return d; } }, set: (k, v) => { try { localStorage.setItem('kaisu.' + k, JSON.stringify(v)); } catch { /* private mode */ } }};
const L = ES ? {say: 'Escuchar: ', dock: 'Reproductor', again: 'Repetir', stop: 'Detener', close: 'Cerrar el reproductor', speed: 'Velocidad', voice: 'Voz', slow: 'lenta', normal: 'normal', fast: 'rápida', v1: 'grabada', v2: 'formantes', fail: 'No se pudo reproducir el sonido en este navegador.', fall: 'Sin conexión con la voz grabada: se usa el sintetizador de reserva.', built: 'Palabra armada con sílabas grabadas.', unknown: 'No se dice: '} : {say: 'Play: ', dock: 'Player', again: 'Play again', stop: 'Stop', close: 'Close the player', speed: 'Speed', voice: 'Voice', slow: 'slow', normal: 'normal', fast: 'fast', v1: 'recorded', v2: 'formants', fail: 'The sound could not be played in this browser.', fall: 'The recorded voice is not available: the built-in synthesiser is used.', built: 'Word put together from recorded syllables.', unknown: 'Not said: '};

/* theme and menu */
$('.theme')?.addEventListener('click', () => { const h = document.documentElement, dark = h.dataset.theme ? h.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches; h.dataset.theme = dark ? 'light' : 'dark'; try { localStorage.setItem('kaisu.theme', h.dataset.theme); } catch { /* private mode */ } });
const menu = $('.menu'), nav = $('#nav'); const shut = f => { nav.classList.remove('open'); menu.setAttribute('aria-expanded', 'false'); if (f) menu.focus(); };
menu?.addEventListener('click', () => { const o = nav.classList.toggle('open'); menu.setAttribute('aria-expanded', o); if (o) $('a', nav).focus(); });
document.addEventListener('keydown', e => { if (e.key !== 'Escape') return; if (nav?.classList.contains('open')) shut(true); else if (dock && !dock.hidden) close(); });
document.addEventListener('click', e => { if (nav?.classList.contains('open') && !e.target.closest('.rail')) shut(); });

/* Kaisu in text becomes a control */
export function arm(scope = document) { for (const k of scope.querySelectorAll('span.k[data-say]:not([role]),span.k-sign[data-say]:not([role])')) { if (k.closest('button,a')) { delete k.dataset.say; continue; } k.setAttribute('role', 'button'); k.tabIndex = 0; if (k.matches('.k-sign')) k.setAttribute('aria-label', L.say + k.dataset.say); else k.title = L.say.trim().replace(':', ''); } }
document.addEventListener('keydown', e => { const k = e.target.closest?.('[data-say][role=button]'); if (k && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); k.click(); } });
document.addEventListener('click', e => {
  const t = e.target.closest('[data-say],[data-talk]'); if (!t) return; if (t.matches('span') && String(getSelection()).length > 1) return; if (t.disabled) return;
  if (t.classList.contains('on')) { V.stop(); return; } if (t.dataset.talk) talk(t); else say(t.dataset.say, {from: t, quiet: 'quiet' in t.dataset});
});

/* the dock */
let dock = null, meanings = null, now = null;
const words = () => meanings || (meanings = fetch(`${root}data/words-${ES ? 'es' : 'en'}.json`).then(r => r.ok ? r.json() : {}).catch(() => { meanings = null; return {}; }));
function build() {
  dock = document.createElement('section'); dock.className = 'dock'; dock.setAttribute('aria-label', L.dock); dock.hidden = true;
  dock.innerHTML = `<button type="button" class="play" aria-label="${L.again}"></button><ol class="words"></ol><div class="set"><label>${L.speed} <select class="sp"><option value="0.6">${L.slow}</option><option value="1">${L.normal}</option><option value="1.3">${L.fast}</option></select></label><label>${L.voice} <select class="vo"><option value="voz">${L.v1}</option><option value="formantes">${L.v2}</option></select></label><button type="button" class="x" aria-label="${L.close}">×</button></div><p class="say-note" role="status" hidden></p>`;
  document.body.append(dock); const sp = $('.sp', dock), vo = $('.vo', dock); sp.value = String(V.speed()); if (!sp.value) sp.value = '1'; vo.value = V.engine();
  sp.onchange = () => { V.setSpeed(+sp.value); again(); }; vo.onchange = () => { V.use(vo.value); again(); }; $('.x', dock).onclick = close; $('.play', dock).onclick = () => now?.playing ? V.stop() : again();
  $('.words', dock).addEventListener('click', e => { const b = e.target.closest('button'); if (b) play(b.dataset.w, {one: b}); });
}
const again = () => now && play(now.text, {});
function close() { V.stop(); dock.hidden = true; document.body.classList.remove('docked'); now?.from?.focus?.({preventScroll: true}); }
async function show(text) {
  if (!dock) build(); const box = $('.words', dock), [M] = await Promise.all([words(), loadSigns(root).catch(() => null)]), list = V.plan(text).groups.flatMap(g => g.words); const shown = text.replace(/[.,?!:;«»"()…¡¿]/g, ' ').split(/\s+/).filter(Boolean);
  box.innerHTML = shown.map(w => { const own = /^[A-Z]/.test(w), p = V.plan(w).groups.flatMap(g => g.words)[0]; if (!p) return ''; const syl = w.split('-').map(x => { try { return syllabify(x.toLowerCase()).map(esc).join('<i>·</i>'); } catch { return esc(x); } }).join('<i>-</i>'); return `<li><button type="button" data-w="${esc(w)}" aria-label="${L.say}${esc(w)}">${svg(w)}<span class="k">${own ? syl.replace(/^./, c => c.toUpperCase()) : syl}</span><span class="ipa">/${esc(V.plan(w).groups.flatMap(g => g.words).map(x => x.ipa).join('.').replaceAll('/', ''))}/</span>${M[w] ? `<span class="m">${esc(M[w])}</span>` : own ? `<span class="m">${ES ? 'nombre' : 'name'}</span>` : ''}</button></li>`; }).join('');
  dock.hidden = false; document.body.classList.add('docked'); return list;
}
function note(t) { const n = $('.say-note', dock); n.textContent = t || ''; n.hidden = !t; }
/* each word of the dock holds one or more spoken words (a compound has several) */
function owners(box) { const o = []; for (const b of box.querySelectorAll('button')) for (const g of V.plan(b.dataset.w).groups) for (const _ of g.words) o.push(b); return o; }
async function play(text, {one, from} = {}) {
  const b = $('.play', dock), box = $('.words', dock), own = one ? [] : owners(box); note(''); box.querySelectorAll('.on').forEach(x => x.classList.remove('on')); const me = now = {...now, text: one ? now.text : text, playing: true, from: from || now?.from}; b.classList.add('on'); b.setAttribute('aria-label', L.stop); from?.classList.add('on'); one?.classList.add('on');
  try { const r = await V.speak(text, {onword: i => { if (one) return; box.querySelectorAll('.on').forEach(x => x.classList.remove('on')); if (i >= 0 && own[i]) { own[i].classList.add('on'); own[i].scrollIntoView({block: 'nearest', inline: 'nearest'}); } }}); if (now === me || !now?.playing) { if (r.engine !== V.engine()) note(L.fall); else if (!r.exact) note(L.built); if (r.unknown?.length) note(L.unknown + r.unknown.join(', ')); } return r; }
  catch (e) { note(e.code === 'empty' ? L.unknown + text : L.fail); }
  finally { me.playing = false; from?.classList.remove('on'); one?.classList.remove('on'); if (now === me) { b.classList.remove('on'); b.setAttribute('aria-label', L.again); } }
}
export async function say(text, {from, quiet} = {}) { if (quiet) { from?.classList.add('on'); try { return await V.speak(text); } catch { return null; } finally { from?.classList.remove('on'); } } V.stop(); if (now) now.playing = false; now = {text, from}; await show(text); return play(text, {from}); }
async function talk(b) { const list = b.dataset.talk.split('|'), rows = [...(b.closest('section,main').querySelectorAll('.talk'))].find(t => t.compareDocumentPosition(b) & 2)?.children || []; b.classList.add('on'); const label = b.textContent; b.textContent = L.stop; let live = true; const halt = () => { live = false; V.stop(); }; b.addEventListener('click', halt, {once: true, capture: true}); for (const [i, t] of list.entries()) { if (!live) break; rows[i]?.classList.add('on'); rows[i]?.scrollIntoView({block: 'nearest', behavior: 'smooth'}); const mine = {text: t}; V.stop(); now = mine; await show(t); await play(t); rows[i]?.classList.remove('on'); if (now.text !== t) break; if (live) await new Promise(r => setTimeout(r, 350)); } b.removeEventListener('click', halt, {capture: true}); b.classList.remove('on'); b.textContent = label; }
export const stop = V.stop;

arm();
document.addEventListener('pointerover', e => { if (e.target.closest?.('[data-say]')) words(); }, {once: true, passive: true});
if ('serviceWorker' in navigator && location.protocol === 'https:' || location.hostname === 'localhost') addEventListener('load', () => navigator.serviceWorker?.register(root + 'sw.js').catch(() => { /* the site works without it */ }));
