/* The recorded voice: one short take for every syllable and every word of the dictionary, made by tools/voice/ from phonemes, never from Spanish spelling.
   The takes are kept in one file per first consonant and vowel. Each file begins with a tick, so that the place of every take is known in any browser. */
import {syllabify, SYLLABLES} from './phonetics.js';
const SYL = new Set(SYLLABLES), TICK = .06;                // the tick is at 60 ms
let base = '', index = null, rate = 22050; const shards = new Map();
export function setBase(u) { base = u; }
async function load() { if (!index) index = fetch(base + 'index.json').then(r => { if (!r.ok) throw new Error('audio ' + r.status); return r.json(); }).catch(e => { index = null; throw e; }); return index; }
function shard(k) {
  if (!shards.has(k)) shards.set(k, (async () => {
    const r = await fetch(`${base}${k}.mp3`); if (!r.ok) throw new Error('audio ' + r.status); const C = window.OfflineAudioContext || window.webkitOfflineAudioContext;
    const b = await new C(1, 1, rate).decodeAudioData(await r.arrayBuffer()), x = b.getChannelData(0), n = Math.floor(.35 * b.sampleRate); let at = 0, m = 0;
    for (let i = 0; i < n; i++) if (Math.abs(x[i]) > m) { m = Math.abs(x[i]); at = i; } return {x, sr: b.sampleRate, zero: at - TICK * b.sampleRate};
  })().catch(e => { shards.delete(k); throw e; })); return shards.get(k);
}
const keyOf = w => w[0] + w.match(/[ieaou]/)[0];
const cut = (s, [t, d]) => { const a = Math.max(0, Math.round(s.zero + t * s.sr)); return s.x.slice(a, a + Math.round(d * s.sr)); };
/** One word. `last`: it closes a phrase. Returns {samples, exact}; not exact when it is put together from syllables. */
async function word(w, last) {
  const ix = await load(), e = ix.units[w];
  if (e) return {samples: cut(await shard(keyOf(w)), last || !e.m ? e.c : e.m), exact: true};
  const parts = syllabify(w), out = []; for (const [i, s] of parts.entries()) { const u = ix.units[s]; if (!u) throw new Error('no take for ' + s); const end = i === parts.length - 1 && last; out.push(cut(await shard(keyOf(s)), end || !u.m ? u.c : u.m)); }
  return {samples: join(out.map(x => ({x, gap: -.012}))), exact: false};
}
/* joins pieces; a negative gap overlaps them */
function join(list) {
  let n = 0; for (const [i, p] of list.entries()) n += p.x.length + (i < list.length - 1 ? Math.round(p.gap * rate) : 0); const out = new Float32Array(Math.max(1, n)); let at = 0;
  for (const [i, p] of list.entries()) { const prev = i ? Math.round(list[i - 1].gap * rate) : 0, ov = prev < 0 ? -prev : 0; for (let j = 0; j < p.x.length; j++) { const k = at + j; if (j < ov) { const a = j / ov; out[k] = out[k] * (1 - a) + p.x[j] * a; } else if (k < out.length) out[k] = p.x[j]; } at += p.x.length + (i < list.length - 1 ? Math.round(p.gap * rate) : 0); } return out;
}
export const bank = {
  id: 'voz', name: 'Voz grabada por sílabas y palabras', stretch: true,
  /** groups of words (see phonetics.plan) -> {samples, rate, marks, exact} */
  async render(groups) {
    const list = [], marks = []; let exact = true, t = 0; rate = 22050;
    for (const [gi, g] of groups.entries()) for (const [i, w] of g.words.entries()) {
      const last = i === g.words.length - 1, r = await word(w.sounds, last); exact = exact && r.exact; const gap = last ? (gi === groups.length - 1 ? 0 : g.pause) : .035;
      marks.push({start: t, end: t + r.samples.length / rate}); list.push({x: r.samples, gap}); t += r.samples.length / rate + gap;
    }
    return {samples: join(list), rate, marks, exact};
  },
  async ready() { await load(); return true; },
  has: w => SYL.has(w),
  shards: async () => Object.keys((await load()).files).map(k => `${base}${k}.mp3`),
};
