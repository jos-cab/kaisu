/* Proper names: one syllable per vowel, from the pronunciation. Port of kaisu/names.py, plus the spelling rules of Spanish. */
(function (root) {
'use strict';
const CL = {}, add = s => s.split(', ').forEach(p => { const [c, ks] = p.split('='); ks.split(' ').forEach(k => CL[k] = c); });
add('p=p f ɸ, b=b v β ʋ, t=t θ ʈ, d=d ð ɖ, k=k q, g=g ɡ ɣ, m=m, n=n ɲ ŋ, l=l r ɾ ʁ ɹ ʎ ɫ ɻ, j=j ʝ, w=w ɥ, h=h x χ ħ ɦ, c=tʃ tɕ ʈʂ tʂ ts ʃ ɕ ʂ dʒ dʑ ʒ, s=s z');
const VO = {}; for (const [v, s] of Object.entries({i: 'iɪyɨ', e: 'eɛəøœɝ', a: 'aɑɐæʌ', o: 'oɔɒ', u: 'uʊɯ'})) for (const c of s) VO[c] = v;
const LIQ = 'ljw', CLOSE = {m: 'n', n: 'n', l: 'l', p: 'k', t: 'k', k: 'k', b: 'k', d: 'k', g: 'k'}, DI = ['ai', 'au', 'oi'], G = {j: [[...'pbgmh'], ['a', 'o', 'u', 'au']], w: [[...'tdgh'], ['a', 'e', 'i', 'ai']]};
function sounds(ipa) { const x = [...ipa.normalize('NFD')].filter(c => !"ːʰʲˈˌ.̯̃͡' -".includes(c)).join(''), o = []; let i = 0; while (i < x.length) { const k = [2, 1].find(k => x.slice(i, i + k).length === k && (x.slice(i, i + k) in CL || x.slice(i, i + k) in VO)); if (!k) throw Error(`el nombre tiene un sonido sin equivalencia: «${x[i]}»`); o.push(x.slice(i, i + k)); i += k; } return o.map(s => CL[s] || VO[s]); }
function adaptSounds(F) {
  const U0 = []; let i = 0; while (i < F.length) { const a = F[i], b = F[i + 1] || '', d = a + ({j: 'i', w: 'u'}[b] || b), nx = F[i + 2] || ''; if (DI.includes(d) && !('jw'.includes(b || '#') && 'ieaou'.includes(nx || '#'))) { U0.push(d); i += 2; } else { U0.push(a); i++; } }
  let U = U0; const isv = x => 'ieaou'.includes(x[0]); let V = U.map((x, k) => isv(x) ? k : -1).filter(k => k >= 0); if (!V.length) { U = [...U.slice(0, 1), 'e', ...U.slice(1)]; V = [1]; }
  const syl = []; let ini = 0; V.forEach((k, n) => { const C = U.slice(ini, k), v = U[k]; let g = '', o; if (C.length > 1 && G[C[C.length - 1]] && G[C[C.length - 1]][0].includes(C[C.length - 2]) && G[C[C.length - 1]][1].includes(v)) g = C.pop(); const prev = n ? U[V[n - 1]].slice(-1) : '';
    if (!C.length) o = n === 0 || prev === 'a' ? 'h' : 'ie'.includes(prev) ? 'j' : 'w'; else if (n === 0) o = C[0] === 's' && C.length > 1 ? C[1] : C[0];
    else { const l = C[C.length - 1], q = C[C.length - 2]; o = C.length > 1 && LIQ.includes(l) && !(LIQ + 'nm').includes(q) ? q : l; const p = C[0]; if (C.length > 1 && p in CLOSE && !(p === o && C.length === 2 && LIQ.includes(l)) && !DI.some(d => syl[syl.length - 1][1].endsWith(d))) syl[syl.length - 1][1] += CLOSE[p]; else if (C.length > 1 && 'mn'.includes(p)) syl[syl.length - 1][1] += 'n'; }
    if (o === 's' && n === 0) o = 'c'; if (['ji', 'wu'].includes(o + g + v[0])) o = 'h'; if (o === 's') g = ''; syl.push([o + g, v]); ini = k + 1; });
  const z = syl[syl.length - 1]; for (const c of U.slice(ini)) if (c in CLOSE && (z[1].length === 1 || CLOSE[c] === 'n')) { z[1] += CLOSE[c]; break; }
  const W = syl.map(([a, b]) => a + b); for (let k = 1; k < W.length; k++) if (W[k - 1] === 'wi' && W[k] === 'se') W[k] = 'ce'; return W.join('');
}
const adapt = ipa => adaptSounds(sounds(ipa));
function fromLetters(w) { w = [...w.toLowerCase().normalize('NFD')].filter(c => /\p{L}/u.test(c)).join('').replace(/ck/g, 'k').replace(/th/g, 't').replace(/qu/g, 'k').replace(/ph/g, 'f').replace(/sch|sh|ch/g, 'ʃ').replace(/([a-zʃ])\1/g, '$1'); return adapt([...w].map(c => ({c: 'k', x: 'ks', q: 'k', y: 'i'})[c] || c).join('')); }
function spanishIpa(w) {
  w = w.toLowerCase().normalize('NFC').replace(/ch/g, 'tʃ').replace(/sh/g, 'ʃ').replace(/ph/g, 'f').replace(/ll/g, 'ʝ').replace(/rr/g, 'r').replace(/qu(?=[eiéí])/g, 'k').replace(/gu(?=[eiéí])/g, 'ɡ').replace(/gü/g, 'ɡw').replace(/g(?=[eiéí])/g, 'x').replace(/c(?=[eiéí])/g, 's').replace(/h/g, '').replace(/ñ/g, 'ɲ').replace(/j/g, 'x').replace(/c|q/g, 'k').replace(/z/g, 's').replace(/v/g, 'b').replace(/y(?=[aeiouáéíóú])/g, 'ʝ').replace(/y/g, 'i').replace(/x(?=$|[^aeiouáéíóú])/g, m => m);
  w = w.replace(/i(?=[aeouáéóú])/g, 'j').replace(/u(?=[aeoáéó])/g, 'w').replace(/([aeoáéó])i/g, '$1j').replace(/([aeoáéó])u/g, '$1w'); return w.normalize('NFD').replace(/\u0301/g, '').normalize('NFC').replace(/([a-zʃʝ])\1/g, '$1'); }
const fromSpanish = w => adapt(spanishIpa(w)), api = {adapt, fromLetters, fromSpanish, spanishIpa}; root.KaisuNames = api; if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof self !== 'undefined' ? self : globalThis);
