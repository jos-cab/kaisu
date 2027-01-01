/* The official signs in two inks, in the browser. Geometry: data/glyphs.json, a copy of script-assets/spec/glyphs.json made by build.py.
   Same result as builder/signs.py; tests/test_site.py compares them. */
import {parts, syllabify, isWord, SYLLABLES} from './voice/phonetics.js';
const ALL = new Set(SYLLABLES);
let D = null;
export const loadSigns = root => D ? Promise.resolve(D) : fetch(root + 'data/glyphs.json').then(r => r.json()).then(d => D = d);
export const setSigns = d => { D = d; };
const num = v => { const s = String(+v.toFixed(3)); return s === '-0' ? '0' : s; }, rad = a => a * Math.PI / 180, dot = (x, y, r, a) => [x + r * Math.cos(rad(a)), y + r * Math.sin(rad(a))];
function segments(t) {
  const w = t.split(/\s+/), o = []; let i = 0, cur = null;
  while (i < w.length) { const c = w[i]; if (c === 'M') { cur = [+w[i + 1], +w[i + 2]]; i += 3; } else if (c === 'L') { const p = [+w[i + 1], +w[i + 2]]; o.push(['L', cur, p]); cur = p; i += 3; } else { const [x, y, g] = [+w[i + 1], +w[i + 2], +w[i + 3]], r = Math.hypot(cur[0] - x, cur[1] - y), a = Math.atan2(cur[1] - y, cur[0] - x) * 180 / Math.PI; o.push(['A', [x, y], r, a, g]); cur = dot(x, y, r, a + g); i += 4; } } return o;
}
function path(t, dx) {
  let o = '', cur = null;
  for (const s of segments(t)) {
    if (s[0] === 'L') { if (!cur || s[1][0] !== cur[0] || s[1][1] !== cur[1]) o += `M${num(s[1][0] + dx)} ${num(s[1][1])}`; o += `L${num(s[2][0] + dx)} ${num(s[2][1])}`; cur = s[2]; continue; }
    const [, [x, y], r, a, g] = s, p = dot(x, y, r, a), k = Math.abs(g) > 180 ? 2 : 1; if (!cur || Math.abs(p[0] - cur[0]) + Math.abs(p[1] - cur[1]) > 1e-6) o += `M${num(p[0] + dx)} ${num(p[1])}`;
    for (let i = 1; i <= k; i++) { cur = dot(x, y, r, a + g * i / k); o += `A${num(r)} ${num(r)} 0 0 ${g > 0 ? 1 : 0} ${num(cur[0] + dx)} ${num(cur[1])}`; }
  } return o;
}
function box(T, F) { let a = 1e9, b = -1e9; const see = x => { a = Math.min(a, x - .5); b = Math.max(b, x + .5); }; for (const t of T) for (const s of segments(t)) if (s[0] === 'L') { see(s[1][0]); see(s[2][0]); } else for (let k = 0; k < 25; k++) see(dot(s[1][0], s[1][1], s[2], s[3] + s[4] * k / 24)[0]); for (const [x, , w] of F) { a = Math.min(a, x); b = Math.max(b, x + w); } return [a, b]; }
/** text -> signs, or null when something cannot be written with them */
export function read(text) {
  const o = [], re = /([A-Za-z]+)|(\d)|(\s+)|([.,?!:…«»()-])|(.)/gu; let m;
  while ((m = re.exec(text.trim()))) {
    if (m[1]) { let w = m[1]; if (/[A-Z]/.test(w[0])) { o.push('nom'); w = w[0].toLowerCase() + w.slice(1); } else if (!isWord(w)) return null; if (w !== w.toLowerCase()) return null; let p; try { p = syllabify(w); } catch { return null; } if (!p || p.some(x => !(ALL.has(x) || x[0] === 's'))) return null; o.push(...p); }
    else if (m[2]) o.push(m[2]); else if (m[3]) o.push(' '); else if (m[4]) o.push(m[4]); else return null;
  } return o.length ? o : null;
}
const move = (t, dx) => t.trim().split(/\s+/).reduce((a, x, i, w) => { let j = i; while (!/[MLA]/.test(w[j])) j--; a.push(i - j === 1 ? String(+x + dx) : x); return a; }, []).join(' ');
export function pieces(text) {
  const S = read(text); if (!S || !D) return null; const g = D.metrica.hueco_silabas, extra = D.metrica.hueco_palabras - g, o = []; let x = 0, h = 0, first = true;
  for (const s of S) {
    if (s === ' ') { h += h ? extra : g + extra; continue; } let gap = h || g; h = 0; let T = [], F = [], w, left;
    if (/^[a-z]+$/.test(s) && s !== 'nom') {
      const {consonant: c, glide: gl, vowel: v, final: f} = parts(s), d = 4 + D.lado.hueco; T = [...D.consonantes[c].trazos.map(t => ['c', t]), ...D.vocales[v].trazos.map(t => ['v', t])]; for (const k of [gl, f]) if (k) for (const t of D.lado[k].trazos) T.push(['c', move(t, d)]);
      w = gl || f ? d + 1 + (gl === 'w' || f === 'n' || f === 'k' ? 1.25 : 0) : 4; left = -.5;
    } else { const e = /\d/.test(s) ? D.digitos[s] : D.puntuacion[s], t = e.trazos || []; F = e.relleno || []; T = t.map(y => ['m', y]); if (/\d/.test(s)) { w = 4; left = -.5; } else { const [a, b] = box(t, F); left = a; w = b - a; } if (s === '-') gap = h = 1.25; if (s === 'nom') h = 1.25; }
    x += first ? 0 : gap; first = false; const dx = x - left; for (const [k, t] of T) o.push([k, 'd', path(t, dx)]); for (const [a, b, c, e] of F) o.push(['m', 'r', [num(a + dx), num(b), num(c), num(e)]]); x += w;
  } return {list: o, width: x};
}
export function svg(text, cls = 'signs') { const p = pieces(text); if (!p) return ''; return `<svg class="${cls}" viewBox="0 -.5 ${num(p.width)} 7.75" style="--w:${num(p.width)}" aria-hidden="true">` + p.list.map(([k, t, d]) => t === 'd' ? `<path class="${k}" d="${d}"/>` : `<rect class="m" x="${d[0]}" y="${d[1]}" width="${d[2]}" height="${d[3]}"/>`).join('') + '</svg>'; }
/* draws the strokes in writing order */
export function write(svgEl, {pace = 1} = {}) {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return; let t = 0;
  for (const p of svgEl.children) { if (p.tagName !== 'path') { p.animate([{opacity: 0}, {opacity: 1}], {duration: 120, delay: t, fill: 'backwards'}); t += 90; continue; } const n = p.getTotalLength(), d = (140 + n * 34) / pace; p.style.strokeDasharray = `${n} ${n + 2}`; const a = p.animate([{strokeDashoffset: n, opacity: 0}, {strokeDashoffset: n * .98, opacity: 1, offset: .02}, {strokeDashoffset: 0, opacity: 1}], {duration: d, delay: t, fill: 'backwards', easing: 'cubic-bezier(.45,.05,.35,1)'}); a.onfinish = () => { p.style.strokeDasharray = ''; }; t += d * .82; }
}
