/* A small formant synthesiser, after Klatt (1980): a voice source and noise through resonators that follow the sounds of Kaisu.
   It knows only the sounds of Kaisu, so it cannot replace one of them by a sound of another language.
   Pure: words in, samples out. It runs in a page, in a worker, and in Node for the tests. */
import {parts} from './phonetics.js';
export const RATE = 22050;
const STEP = 110;                                   // samples per frame: 5 ms
// Hz. Five plain vowels, far apart from each other.
const V = {i: [290, 2330, 3050], e: [440, 2030, 2700], a: [750, 1320, 2550], o: [480, 870, 2500], u: [310, 720, 2350], j: [280, 2200, 2950], w: [300, 700, 2250]};
// Where the second and third resonances point while a consonant is closed.
const LOCUS = {p: [200, 850, 2200], b: [200, 850, 2200], m: [250, 900, 2200], t: [220, 1750, 2700], d: [220, 1750, 2700], n: [260, 1700, 2650], l: [370, 1350, 2750], c: [230, 1950, 2700], s: [260, 1700, 2650], k: [230, 0, 0], g: [230, 0, 0]};
const velar = v => v[1] > 1600 ? [230, 2350, 2900] : v[1] > 1100 ? [230, 1650, 2150] : [230, 1000, 2250];
const locus = (c, v) => c === 'k' || c === 'g' ? velar(v) : LOCUS[c] || v;
const mix = (a, b, k) => a.map((x, i) => x + (b[i] - x) * k);

/** Turns words into a list of short states: how long, which resonances, and how much voice, breath and noise. */
export function score(words, {speed = 1, last = true} = {}) {
  const S = [], r = 1 / speed;
  const add = (ms, f, o = {}) => S.push({d: Math.max(5, ms * r), f: f.slice(0, 3), g: f.slice(0, 3), v: 0, h: 0, n: 0, z: 0, nf: 0, nb: 0, st: 0, ...o});
  const glideTo = (ms, f, g, o) => { add(ms, f, o); S[S.length - 1].g = g.slice(0, 3); };
  words.forEach((w, wi) => w.syllables.forEach((syl, si) => {
    const p = parts(syl), stress = si === 0, end = wi === words.length - 1 && si === w.syllables.length - 1 && last;
    const first = V[p.glide || p.vowel[0]], L = locus(p.consonant, first), start = S.length === 0, accent = stress ? 1 : .35, o = {st: accent};
    const nuc = V[p.vowel[0]], gl = {...o, v: .85};
    // --- consonant
    switch (p.consonant) {
      case 'p': case 't': case 'k': {
        if (!start) add(75, L);
        const nf = {p: 900, t: 4300, k: L[1] * 1.02}[p.consonant], nb = {p: 900, t: 2400, k: 380}[p.consonant];
        add({p: 6, t: 7, k: 20}[p.consonant], L, {n: {p: .4, t: .62, k: 1.25}[p.consonant], nf, nb});
        add({p: 20, t: 26, k: 34}[p.consonant], mix(L, first, .45), {h: .4, n: {p: 0, t: .03, k: .18}[p.consonant], nf, nb}); break;
      }
      case 'b': case 'd': case 'g': {
        add(start ? 70 : 62, [190, L[1], L[2]], {v: .2, bar: 1, st: accent});
        add(7, L, {v: .35, n: {b: .16, d: .22, g: .5}[p.consonant], nf: {b: 800, d: 3400, g: L[1]}[p.consonant], nb: {b: 900, d: 1900, g: 420}[p.consonant]}); break;
      }
      case 'c': if (!start) add(70, L); add(8, L, {n: .6, nf: 3300, nb: 1500}); add(82, mix(L, first, .2), {n: .62, nf: 2900, nb: 900, hi: 1}); break;
      case 's': add(105, mix(L, first, .15), {n: .5, nf: 6300, nb: 2100}); break;
      case 'h': add(82, first, {h: .75, n: .16, nf: Math.max(1100, first[1]), nb: 700}); break;
      case 'm': case 'n': add(start ? 85 : 78, [260, p.consonant === 'm' ? 1000 : 1600, 2400], {v: .8, z: p.consonant === 'm' ? 1 : 2, st: accent}); break;
      case 'l': add(start ? 80 : 68, L, {v: .62, lat: 1, st: accent}); break;
      case 'j': case 'w': add(85, V[p.consonant], {...gl, v: .6}); break;
    }
    // --- way into the vowel
    const into = {l: 30, m: 32, n: 34, j: 75, w: 75, h: 20, s: 42, c: 42}[p.consonant] || 48;
    const from = p.consonant === 'h' ? first : p.consonant === 'j' || p.consonant === 'w' ? V[p.consonant] : mix(L, first, 'ptk'.includes(p.consonant) ? .45 : .2);
    if (p.glide) { glideTo(38, from, first, gl); add(34, first, gl); glideTo(70, first, nuc, {...o, v: .95}); }
    else glideTo(into, from, nuc, {...o, v: .9});
    // --- vowel
    const long = (stress ? 1 : .8) * (end ? 1.3 : 1), V1 = {...o, v: 1}, off = V[p.vowel[1]];
    const fin = p.final, out = fin ? mix(locus(fin, off || nuc), off || nuc, fin === 'k' ? .1 : .2) : null;
    if (off) { add(78 * long, nuc, V1); glideTo(85 * long, nuc, mix(nuc, off, .92), V1); add(48 * long, mix(nuc, off, .92), {...o, v: .85}); }
    else add((fin ? 78 : 108) * long, nuc, V1);
    if (fin) glideTo(fin === 'l' ? 52 : 44, off ? mix(nuc, off, .92) : nuc, fin === 'l' ? mix([340, 1000, 2850], off || nuc, .1) : out, {...o, v: .85});
    // --- final
    if (fin === 'n') add(end ? 125 : 82, [260, 1600, 2500], {v: .78, z: 2, st: accent});
    if (fin === 'l') add(end ? 135 : 98, [360, 950, 2900], {v: .66, lat: 1, st: accent});
    if (fin === 'k') {
      const K = velar(off || nuc), next = w.syllables[si + 1] || (words[wi + 1] && words[wi + 1].syllables[0]);
      add(next ? 58 : 80, K); if (!next || next[0] !== 'k') { add(20, K, {n: 1.5, nf: K[1], nb: 380}); add(next ? 34 : 50, K, {h: .35, n: .35, nf: K[1], nb: 500}); }
    }
    if (end && !fin) glideTo(45, off ? mix(nuc, off, .92) : nuc, off ? mix(nuc, off, .92) : nuc, {...o, v: .3});
    S[S.length - 1].wordEnd = si === w.syllables.length - 1 ? wi + 1 : 0;
  }));
  return S;
}

class Resonator {
  constructor() { this.a = this.y1 = this.y2 = this.b = this.c = 0; }
  set(f, bw) { const q = Math.exp(-Math.PI * bw / RATE); this.c = -q * q; this.b = 2 * q * Math.cos(2 * Math.PI * f / RATE); this.a = 1 - this.b - this.c; }
  run(x) { const y = this.a * x + this.b * this.y1 + this.c * this.y2; this.y2 = this.y1; this.y1 = y; return y; }
}
class AntiResonator extends Resonator {
  run(x) { const y = (x - this.b * this.y1 - this.c * this.y2) / this.a; this.y2 = this.y1; this.y1 = x; return y; }
}
/** -> {samples: Float32Array, rate, marks: [{word, start, end}] in seconds} */
export function synthesize(words, {speed = 1, pitch = 118, last = true} = {}) {
  const S = score(words, {speed, last}), frames = [], marks = []; let t = 0, w0 = 0;
  for (const s of S) {
    const n = Math.max(1, Math.round(s.d / 5));
    for (let i = 0; i < n; i++) { const k = (1 - Math.cos(Math.PI * (i + .5) / n)) / 2; frames.push({...s, f: mix(s.f, s.g, k)}); }
    t += n; if (s.wordEnd) { marks.push({word: s.wordEnd - 1, start: w0 * STEP / RATE, end: t * STEP / RATE}); w0 = t; }
  }
  const N = frames.length, tail = 8, out = new Float32Array((N + tail) * STEP), key = ['v', 'h', 'n'];
  // levels move in about 10 ms, except in the bursts
  const lev = key.map(k => frames.map((f, i) => { const a = frames[Math.max(0, i - 1)][k], b = frames[Math.min(N - 1, i + 1)][k]; return k === 'n' ? f[k] : (a + 2 * f[k] + b) / 4; }));
  const str = frames.map((_, i) => { let s = 0, c = 0; for (let j = Math.max(0, i - 8); j <= Math.min(N - 1, i + 8); j++) { s += frames[j].st; c++; } return s / c; });
  const R = [1, 2, 3, 4, 5].map(() => new Resonator()), NP = new Resonator(), NZ = new AntiResonator(), FR = new Resonator(), F2 = new Resonator(), tilt = {y: 0}, bar = new Resonator(); bar.set(190, 90);
  let seed = 20270101, phase = 0, hp = 0, hx = 0, T = 0, amp = 0; const rnd = () => (seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x3fffffff - 1;
  for (let i = 0; i < N + tail; i++) {
    const f = frames[Math.min(i, N - 1)], quiet = i >= N ? 0 : 1, x = i / Math.max(1, N), F0 = pitch * (1.06 - .2 * x) * (1 + .09 * (str[Math.min(i, N - 1)] || 0)) * (last && x > .85 ? 1 - .6 * (x - .85) : 1);
    const wide = f.h > .2 && !f.v ? 1.8 : 1, fr = [f.f[0], f.f[1], f.f[2], 3500, 4400], bw = [f.z ? 90 : f.lat ? 75 : 62, f.z ? 260 : f.lat ? 130 : 88, f.z ? 300 : 140, 230, 300];
    R.forEach((r, k) => r.set(fr[k], bw[k] * wide)); NP.set(f.z ? 260 : 500, 90); NZ.set(f.z ? (f.z === 1 ? 850 : 1450) : 500, 90 + (f.z ? 30 : 0)); if (f.nf) { FR.set(Math.min(f.nf, 9500), f.nb); F2.set(f.hi ? 4300 : Math.min(9800, f.nf * 1.25), f.nb * 1.3); }
    for (let j = 0; j < STEP; j++) {
      const k = j / STEP, at = L => { const a = L[Math.min(i, N - 1)], b = L[Math.min(i + 1, N - 1)]; return (a + (b - a) * k) * quiet; }, v = at(lev[0]), h = at(lev[1]), n = at(lev[2]);
      // glottis: an open phase that closes fast (Rosenberg), differentiated
      phase += F0 / RATE; if (phase >= 1) { phase -= 1; T++; amp = 1 + .03 * Math.sin(T * 2.1); }
      const g = phase < .42 ? .5 * Math.PI / .42 * Math.sin(Math.PI * phase / .42) * .28 : phase < .58 ? -Math.PI / .32 * Math.sin(Math.PI * (phase - .42) / .32) * .3 : 0;
      tilt.y += .78 * (g * amp - tilt.y); const noise = rnd(), breath = noise * (h * .55 + v * .012 * (phase < .58 ? 1 : .3));
      let y; if (f.bar) y = bar.run(tilt.y * v * 1.3); else { bar.run(0); y = 0; }
      let c = (f.bar ? 0 : tilt.y * v) + breath; for (const r of R) c = r.run(c); c = NZ.run(NP.run(c)); y += c * (f.z ? .55 : f.lat ? .8 : 1);
      const q = FR.run(noise * n) + .6 * F2.run(noise * n); y += q * (f.nf > 2500 ? 1.15 : 1.5);
      const z = y - hx + .985 * hp; hx = y; hp = z; out[i * STEP + j] = z;
    }
  }
  let m = 0; for (const s of out) m = Math.max(m, Math.abs(s)); if (m) for (let i = 0; i < out.length; i++) out[i] = Math.tanh(out[i] / m * 1.15) * .78;
  return {samples: out, rate: RATE, marks};
}
