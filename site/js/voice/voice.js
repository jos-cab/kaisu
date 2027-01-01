/* Says Kaisu. The page asks here and does not know which engine answers:
     speak('mi wal man.', {speed: .8, onword})      stop()      engines()      use('formantes')
   An engine is {id, name, render(groups, {speed}) -> {samples, rate, marks}}; `stretch` says that the speed is set while playing.
   To add one (a trained model, real recordings), call register(). Nothing leaves the browser. */
import {plan} from './phonetics.js';
import {bank, setBase} from './bank.js';
import {synthesize, RATE} from './formant.js';
const formants = {id: 'formantes', name: 'Sintetizador por formantes', stretch: false, async render(groups, {speed}) {
  const all = [], marks = []; let t = 0; for (const [i, g] of groups.entries()) { const r = synthesize(g.words, {speed}), gap = i < groups.length - 1 ? g.pause : 0; for (const m of r.marks) marks.push({start: t + m.start, end: t + m.end}); all.push(r.samples, new Float32Array(Math.round(gap * RATE))); t += r.samples.length / RATE + gap; }
  const n = all.reduce((a, x) => a + x.length, 0), s = new Float32Array(n); let k = 0; for (const x of all) { s.set(x, k); k += x.length; } return {samples: s, rate: RATE, marks, exact: true};
}};
const ENGINES = new Map([[bank.id, bank], [formants.id, formants]]), cache = new Map(), LIMIT = 80;
const store = {get: k => { try { return localStorage.getItem('kaisu.' + k); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem('kaisu.' + k, v); } catch { /* private mode */ } }};
let player = null, current = null, turn = 0;
export const register = e => ENGINES.set(e.id, e), engines = () => [...ENGINES.values()].map(({id, name}) => ({id, name}));
export const engine = () => ENGINES.has(store.get('voice')) ? store.get('voice') : 'voz', use = id => { if (ENGINES.has(id)) store.set('voice', id); };
export const speed = () => +(store.get('speed') || 1) || 1, setSpeed = v => store.set('speed', String(v));
export {setBase};
function wav({samples, rate}) {
  const n = samples.length, b = new DataView(new ArrayBuffer(44 + n * 2)), s = (o, t) => [...t].forEach((c, i) => b.setUint8(o + i, c.charCodeAt(0)));
  s(0, 'RIFF'); b.setUint32(4, 36 + n * 2, true); s(8, 'WAVEfmt '); b.setUint32(16, 16, true); b.setUint16(20, 1, true); b.setUint16(22, 1, true); b.setUint32(24, rate, true); b.setUint32(28, rate * 2, true); b.setUint16(32, 2, true); b.setUint16(34, 16, true); s(36, 'data'); b.setUint32(40, n * 2, true);
  for (let i = 0; i < n; i++) b.setInt16(44 + i * 2, Math.max(-1, Math.min(1, samples[i])) * 32767, true); return URL.createObjectURL(new Blob([b], {type: 'audio/wav'}));
}
async function prepare(text, v, id) {
  const e = ENGINES.get(id), key = [id, e.stretch ? 1 : v, text].join('|'); if (cache.has(key)) { const c = cache.get(key); cache.delete(key); cache.set(key, c); return c; }
  const p = plan(text); if (!p.groups.length) throw Object.assign(new Error('nothing to say'), {code: 'empty', unknown: p.unknown});
  let r, used = id; try { r = await e.render(p.groups, {speed: v}); } catch (err) { if (id === formants.id) throw err; used = formants.id; r = await formants.render(p.groups, {speed: v}); }   // no connection, or an old browser
  const c = {url: wav(r), marks: r.marks, exact: r.exact, engine: used, rate: ENGINES.get(used).stretch ? v : 1, seconds: r.samples.length / r.rate, unknown: p.unknown}; if (used === id) { cache.set(key, c); if (cache.size > LIMIT) { const [k, o] = cache.entries().next().value; cache.delete(k); URL.revokeObjectURL(o.url); } } return c;
}
export function stop() { turn++; if (player) { player.pause(); player.onended = null; } if (current) { const c = current; current = null; c(); } }
/** Resolves when it ends or is stopped: {engine, exact, unknown, seconds}. */
export async function speak(text, {speed: v = speed(), engine: id = engine(), onword, onstart} = {}) {
  stop(); const mine = ++turn; if (!player) player = new Audio(); const a = player; const c = await prepare(text, v, id); if (mine !== turn) return c;
  return new Promise((ok, no) => {
    let raf = 0, last = -1; const end = () => { cancelAnimationFrame(raf); if (onword) onword(-1); if (current === end) current = null; ok(c); }; current = end;
    a.src = c.url; a.preservesPitch = a.mozPreservesPitch = a.webkitPreservesPitch = true; a.defaultPlaybackRate = a.playbackRate = c.engine === id && ENGINES.get(id).stretch ? v : 1; a.onended = end; a.onerror = () => { end(); };
    const tick = () => { if (mine !== turn) return; const t = a.currentTime, k = c.marks.findIndex(m => t >= m.start - .02 && t < m.end + .03); if (k >= 0 && k !== last) { last = k; if (onword) onword(k); } raf = requestAnimationFrame(tick); };
    /* without a sound output some browsers wait for ever */
    const late = setTimeout(() => { if (mine === turn && !a.currentTime) { a.pause(); current = null; no(Object.assign(new Error('no sound output'), {code: 'silent'})); } }, 5000); a.addEventListener('timeupdate', () => clearTimeout(late), {once: true});
    a.play().then(() => { if (onstart) onstart(c); if (onword) tick(); }).catch(e => { if (mine === turn) { current = null; no(e); } else ok(c); });
  });
}
export {plan};
