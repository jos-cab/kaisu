/* Kaisu 1.0: phonology, text and the official parser. A line-by-line port of kaisu/{phonology,text,numbers,grammar}.py.
   tests/test_translator.py checks that both give the same structures on every sentence of the corpus. */
(function (root) {
'use strict';
const V = ['i', 'e', 'a', 'o', 'u'], DIPH = ['ai', 'au', 'oi'], INI = [...'ptkbdgmnljwhc'], FIN = ['n', 'l', 'k'], CL = {j: [[...'pbgmh'], ['a', 'o', 'u'], ['au']], w: [[...'tdgh'], ['a', 'e', 'i'], ['ai']]};
const RIMES = [...V.flatMap(v => ['', ...FIN].map(f => v + f)), ...DIPH, ...DIPH.map(d => d + 'n')];
const SYL = new Set([...INI.flatMap(c => RIMES.map(r => c + r)).filter(s => !['ji', 'wu'].includes(s.slice(0, 2))), ...Object.entries(CL).flatMap(([g, [cs, vs, ds]]) => [...cs.flatMap(c => vs.flatMap(v => ['', ...FIN].map(f => c + g + v + f))), ...cs.flatMap(c => ds.map(d => c + g + d))])]);
const PERSON = {m: 'yo', t: 'tú o ustedes', l: 'él, ella, ello', d: 'nosotros', g: 'ellos, la gente', c: 'que (relativo)'}, TENSE = {i: 'presente', a: 'pasado', u: 'futuro', e: 'condicional', o: 'no es sujeto, o deseo'};
const GRID = Object.keys(PERSON).flatMap(p => Object.keys(TENSE).map(v => p + v)), GR = Object.fromEntries(GRID.map(g => [g.toUpperCase(), g]));
const isV = c => c !== undefined && c !== '' && 'ieaou'.includes(c);
function syllabify(s) {
  const o = []; let i = 0;
  while (i < s.length) {
    let j = i + 1; if ('jw'.includes(s[j] || '#')) j++;
    if (!isV(s[j])) throw Error(`no se puede dividir en sílabas desde «${s.slice(i)}»`);
    const d = DIPH.includes(s.slice(j, j + 2)); j += d ? 2 : 1;
    if (j < s.length && (d ? ['n'] : FIN).includes(s[j])) { const k = j + 1, g = 'jw'.includes(s[k] || '#') && CL[s[k]][0].includes(s[j]) && k + 1 < s.length + 1 && k + 1 <= s.length - 0 && s[k + 1] !== undefined; if (!isV(s[k]) && !g) j++; }
    o.push(s.slice(i, j)); i = j;
  }
  return o;
}
function splitWords(s) { const w = []; for (const x of syllabify(s)) if (x[0] === 's' && w.length) w[w.length - 1] += x; else w.push(x); return w; }
const countSyllables = w => (w.match(/ai|au|oi|[ieaou]/g) || []).length;
function wordErrors(w) {
  if (!w) return ['vacía']; const odd = [...new Set(w)].filter(c => !'ptkbdgmnljwhcsieaou'.includes(c)); if (odd.length) return ['tiene letras que el idioma no usa: ' + odd.join(' ')];
  if (w[0] === 's') return ['ninguna palabra empieza por s']; const [a, ...r] = w.split('s'), e = []; if (!SYL.has(a)) e.push(`«${a}» no es una sílaba posible`); for (const x of r) if (!RIMES.includes(x)) e.push(`«s${x}» no es una parte interna posible`); if (r.length > 2) e.push('más de tres sílabas'); return e;
}
const ipa = w => w.replace(/ai|au|oi|c|s/g, x => ({ai: 'ai̯', au: 'au̯', oi: 'oi̯', c: 't͡ʃ', s: '.s'})[x]);

/* ---------- dictionary */
const D = {roots: {}, compounds: {}, form: {}};
function load(data) { for (const r of data.roots) { D.roots[r.id] = r; D.form[r.form] = r; } for (const c of data.compounds) D.compounds[c.id] = c; D.meanings = data.meanings || {}; }
const head = u => { const p = u.split('-'); return p[0] === 'opp' && p.length > 1 ? p[1] : p[0]; };

/* ---------- numbers */
const DIG = 'zero one two three four five six seven eight nine'.split(' '), POW = [[1e6, 'million'], [1000, 'thousand'], [100, 'hundred'], [10, 'ten']];
function sayNumber(x) {
  const s = String(x); if (s[0] === '-') return ['opp', ...sayNumber(s.slice(1))]; if (s.includes('.')) { const [a, b] = s.split('.'); return [...sayNumber(a), 'point', ...[...b].map(c => DIG[+c])]; }
  let n = parseInt(s, 10); if (n < 10) return [DIG[n]]; const o = []; for (const [v, p] of POW) { const q = Math.floor(n / v); n %= v; if (q) o.push(...(q === 1 ? [] : sayNumber(q)), p); } return n ? [...o, DIG[n]] : o;
}
function readNumber(p) {
  if (p.includes('point')) { const k = p.indexOf('point'); return parseFloat(readNumber(p.slice(0, k)) + '.' + p.slice(k + 1).map(x => DIG.indexOf(x)).join('')); }
  const g = q => { if (!q.length) return null; if (q.length === 1 && q[0] === 'zero') return 0; for (const [v, n] of POW) if (q.includes(n)) { const k = v === 1e6 ? q.lastIndexOf(n) : q.indexOf(n); return (k ? g(q.slice(0, k)) : 1) * v + (k + 1 < q.length ? g(q.slice(k + 1)) : 0); } if (q.length !== 1) throw Error('número'); return DIG.indexOf(q[0]); };
  const r = g([...p]); if (sayNumber(r).join(' ') !== p.join(' ')) throw Error('número mal formado'); return r;
}

/* ---------- text */
const PUN = new Set('.,?!:;()"«»');
function word(t) { if (GR[t]) return GR[t]; if (t[0] === '=') return nameForm(t); if (t.includes('-')) { const o = [], ps = t.split('-'); for (let k = 0; k < ps.length; k++) { if (ps[k][0] === '=') { o.push(nameForm(ps.slice(k).join('-'))); break; } if (!D.roots[ps[k]]) throw Error(`«${ps[k]}» no está en el diccionario`); o.push(D.roots[ps[k]].form); } return o.join('-'); } if (!D.roots[t]) throw Error(`«${t}» no está en el diccionario`); return D.roots[t].form; }
const NM = typeof module !== 'undefined' && module.exports ? require('./names.js') : root.KaisuNames;
function nameForm(t) { const f = t[1] === '=' ? t.slice(2).toLowerCase() : NM.fromLetters(t.slice(1)); return f[0].toUpperCase() + f.slice(1); }        // ==Form is already adapted; =Name is adapted from its letters
function write(g) {
  const o = []; let glue = false, q = false;
  for (let t of g.trim().split(/\s+/)) {
    if ('.,?!:;)'.includes(t) || (t === '"' && q)) { if (t === '"') { q = false; t = '»'; } o[o.length - 1] += t; continue; }
    if (t === '(' || t === '"') { if (t === '"') { q = true; t = '«'; } if (glue) o[o.length - 1] += t; else o.push(t); glue = true; continue; }
    const w = word(t); if (glue) { o[o.length - 1] += w; glue = false; } else o.push(w);
  }
  return o.join(' ');
}
function read(text) {
  const inv = Object.fromEntries(Object.entries(GR).map(([a, b]) => [b, a])), o = [];
  for (const t of text.match(/[A-Za-z]+(?:-[A-Za-z]+)*|[.,?!:;()"«»]|[^\sA-Za-z.,?!:;()"«»]+/g) || []) {
    if (PUN.has(t)) { o.push(t === '«' || t === '»' ? '"' : t); continue; } if (!/^[A-Za-z-]+$/.test(t)) throw Error(`«${t}» no se usa en la escritura latina del idioma`);
    o.push(t.split('-').map(p => { if (inv[p]) return inv[p]; if (D.form[p]) return D.form[p].id; if (/^[A-Z]/.test(p)) { const e = wordErrorsName(p.toLowerCase()); if (e) throw Error(`«${p}»: ${e}`); return '==' + p; } const e = wordErrors(p); throw Error(e.length ? `«${p}» no puede ser una palabra: ${e.join('; ')}` : `«${p}» se puede pronunciar, pero no está en el diccionario`); }).join('-'));
  }
  return o.join(' ');
}
function wordErrorsName(w) { try { return syllabify(w).every(x => SYL.has(x) || (x[0] === 's' && RIMES.includes(x.slice(1)))) && w[0] !== 's' ? null : 'no es un nombre posible'; } catch (e) { return e.message; } }

/* ---------- parser */
const S = s => new Set(s.split(' '));
const SUJ = new Set([...'MTLDG'].flatMap(p => [...'IAUE'].map(v => p + v))), LIG = S('LI LA LU LE'), PRO = S('MO TO LO DO GO'), REL = S('CI CA CU CE'), REJ = new Set([...SUJ, ...PRO, ...REL, 'CO']);
const DEGREE = S('more less most much few too enough nearly'), ALWAYS_WITH = S('like if because so while until'), FOCO = S('only even also'), ENDS = new Set('.?!:;'), NAMED = S('ORACION CL PRED RELATIVA'), NUL = ['-'];
class GlossError extends Error {}
function tok(t) {
  if (t === ',' || t === 'closer') return ['cierre', t, '', '', t]; if (t === '"Q"') return ['T', t, '', 'cita', t]; if (REJ.has(t)) return ['rej', t, '', '', t]; if (t[0] === '=') return ['nom', t, '', '', t];
  const n = head(t); if (n[0] === '=') return ['nom', t, '', '', t]; for (const u of t.split('-')) if (u[0] !== '=' && !D.roots[u]) throw new GlossError(`«${u}» no está en el diccionario`);
  const r = D.roots[n]; let m = r.frame; if (t.includes('-') && r.class === 'E' && m.includes('d')) m = m.replaceAll('d', 't'); return [t.includes('-') && r.class === 'N' ? 'T' : r.class, t, m, r.field, n];
}
const isNul = a => a.length === 1 && a[0] === '-', add = (d, e, c, a) => { const x = d.get(e); if (x) d.set(e, [x[0] + c, x[1]]); else d.set(e, [c, a]); }, M = (...x) => new Map(x), desc = m => [...m].sort((a, b) => b[0] - a[0]);
class Parser {
  constructor(g) { this.t = g.map(tok); this.n = this.t.length; this.m = new Map(); }
  cl(i) { return i < this.n && i >= 0 ? this.t[i][0] : null; } w(i) { return i < this.n && i >= 0 ? this.t[i][1] : null; } mk(i) { return i < this.n ? this.t[i][2] : ''; }
  leaf(i, e) { return M([i + 1, [1, [e, this.w(i)]]]); }
  p(name, i, ...x) { const k = name + '|' + i + '|' + x.join('|'); let r = this.m.get(k); if (!r) { this.m.set(k, M()); r = M(); for (const [e, [c, a]] of this['_' + name](i, ...x)) r.set(e, [c, NAMED.has(name) && a[0] !== name ? [name, a] : a]); this.m.set(k, r); } return r; }
  run(p, i) { return typeof p === 'function' ? p(i) : this.p(p, i); }
  seq(i, ...ps) { let st = M([i, [1, []]]); for (const p of ps) { const nu = M(); for (const [e, [c, a]] of desc(st)) for (const [e2, [c2, a2]] of desc(this.run(p, e))) add(nu, e2, c * c2, [...a, a2]); st = nu; } const o = M(); for (const [e, [c, a]] of st) o.set(e, [c, a.length !== 1 ? a : a[0]]); return o; }
  alt(...rs) { const o = M(); for (const r of rs) for (const [e, [c, a]] of r) add(o, e, c, a); return o; }
  opt(p) { return i => this.alt(this.run(p, i), M([i, [1, NUL]])); } when(i, c, e) { return c ? this.leaf(i, e) : M(); }
  _ORACION(i) { const o = M(); for (const [e, [c, a]] of this.seq(i, this.opt('coord'), 'cadena')) { add(o, e, c, a); if (this.w(e) === 'q') add(o, e + 1, c, ['pregunta', a]); } return o; }
  _coord(i) { return this.when(i, this.cl(i) === 'C', 'une'); } _cierre(i) { return this.when(i, this.cl(i) === 'cierre', 'cierra'); }
  _cadena(i) {
    const u = this.p('UNIDAD', i), o = new Map(u);
    for (const [e, [c, a]] of desc(u)) { let x = e; const cie = this.cl(x) === 'cierre'; if (cie) x++; const y = this.cl(x) === 'C' ? x + 1 : x; if (y === e || y >= this.n) continue; if (!cie && !SUJ.has(this.w(y))) continue;
      if (cie && y === x && a[0] === 'fragmento' && (['FP', 'circ', 'interj'].includes(a[1][0]) || LIG.has(this.w(y)))) continue; for (const [e2, [c2, a2]] of this.p('cadena', y)) add(o, e2, c * c2, ['sigue', a, a2]); }
    return o;
  }
  _UNIDAD(i) {
    const b = this.seq(i, 'ajustes', 'clausula'); let pend = new Map(b);
    while (pend.size) { const nu = M(); for (const [e, [c, a]] of pend) if (this.cl(e) === 'cierre') for (const [e2, [c2, a2]] of this.p('frases', e + 1)) if (e2 > e + 1) add(nu, e2, c * c2, ['aparte', a, a2]); for (const [e, [c, a]] of nu) add(b, e, c, a); pend = nu; }
    const o = this.alt(b, this.p('fragmento', i)); if (this.cl(i) === 'I' && this.cl(i + 1) === 'cierre') for (const [e, [c, a]] of this.p('FN', i + 2, '')) add(o, e, c, ['fragmento', ['interj', this.w(i)], a]); return o;
  }
  _ajustes(i) { const o = M([i, [1, NUL]]); for (const [e, [c, a]] of this.p('ajuste', i)) { const e1 = this.cl(e) === 'cierre' ? e + 1 : e; if (e1 >= this.n) continue; if (a[0] === 'FN' && e1 === e && (!SUJ.has(this.w(e)) || LIG.has(this.w(e)))) continue; for (const [e2, [c2, a2]] of this.p('ajustes', e1)) add(o, e2, c * c2, isNul(a2) ? ['ajuste', a] : ['ajuste', a, a2]); } return o; }
  _ajuste(i) { const o = this.alt(this.p('FP', i), this.p('circ', i), this.when(i, this.cl(i) === 'I' || (this.w(i) === 'no' && [null, 'cierre'].includes(this.cl(i + 1))), 'interj')); return this.cl(i) === 'T' && this.t[i][3] === 'time' ? this.alt(o, this.p('FN1', i)) : o; }
  _circ(i) { return this.when(i, this.cl(i) === 'D', 'circ'); }
  _fragmento(i) { const o = M(); for (const [e, [c, a]] of this.alt(this.p('FN', i, 's'), this.p('FC', i), this.cl(i) !== 'T' ? this.p('ajuste', i) : M())) o.set(e, [c, ['fragmento', a]]); return o; }
  _clausula(i) { return this.alt(this.p('CL', i), this.p('orden', i), this.p('deseo', i)); }
  _CL(i) { if (SUJ.has(this.w(i))) return this.seq(i, k => this.leaf(k, 'sujeto'), 'PRED'); if (PRO.has(this.w(i)) && LIG.has(this.w(i + 1))) return M(); return this.alt(this.seq(i, k => this.p('FN', k, 'ns'), 'nexo', 'PRED'), this.seq(i, 'sujcorto', 'predcorto')); }
  _nexo(i) { return this.when(i, LIG.has(this.w(i)), 'nexo'); }
  _sujcorto(i) { if (this.cl(i) === 'E') return M(); return this.map(this.p('FN', i, 'c'), a => ['sujeto', a]); }
  map(r, f) { const o = M(); for (const [e, [c, a]] of r) o.set(e, [c, f(a)]); return o; }
  _predcorto(i) { let j = i; while (this.cl(j) === 'A' || this.w(j) === 'now') j++; return this.cl(j) === 'E' ? this.p('PRED', i) : M(); }
  _orden(i) { return this.map(this.seq(i, 'advs', 'VP'), a => ['orden', a]); } _VP(i) { return this.cl(i) === 'E' ? this.p('FV', i) : this.cl(i) === 'Q' ? this.p('causa', i) : M(); }
  _causa(i) { return this.seq(i, 'FC', k => this.p('FN', k, ''), 'frases'); }
  _deseo(i) { return PRO.has(this.w(i)) ? this.map(this.seq(i, k => this.when(k, PRO.has(this.w(k)), 'sujeto'), 'advs', 'pred1'), a => ['deseo', a]) : M(); }
  _advs(i) { let j = i; const a = []; while (['A', 'X'].includes(this.cl(j)) || this.w(j) === 'now') a.push(this.w(j++)); return M([j, [1, a.length ? ['adv', ...a] : NUL]]); }
  _PRED(i) { const o = this.seq(i, 'advs', 'pred1'), r = new Map(o); for (const [e, [c, a]] of o) if (this.cl(e) === 'C') { if (['T', 'nom', 'K', 'N', 'W', 'rej', 'P', 'D'].includes(this.cl(e + 1))) continue; for (const [e2, [c2, a2]] of this.p('PRED', e + 1)) add(r, e2, c * c2, ['y', a, a2]); } return r; }
  _pred1(i) {
    const c = this.cl(i); if (c === 'E') return this.p('FV', i); if (c === 'Q') return this.p('predcual', i); if (c === 'P') return this.seq(i, 'FP', 'frases');
    if (this.w(i) === 'of') return this.seq(i, k => this.map(this.p('FN1', k + 1, 'n'), a => ['de', a]), 'frases'); if (c === 'D') return this.seq(i, 'circ', 'frases'); if (DEGREE.has(this.w(i))) return this.seq(i, 'FC0', 'frases'); return this.seq(i, k => this.p('FN', k, ''), 'frases');
  }
  _predcual(i) {
    const q = this.p('FC', i), m = this.mk(i), o = this.seq(i, 'FC', 'frases');
    for (const [e, [c, a]] of q) { let x = M(); if (m.includes('c')) x = this.alt(x, this.p('contenido', e)); if (m.includes('v')) x = this.alt(x, this.seq(e, 'advs', 'VP')); if (this.cl(e) !== 'E') x = this.alt(x, e === i + 1 || this.cl(e) === 'T' ? this.seq(e, k => this.p('FN', k, ''), 'frases') : M()); for (const [e2, [c2, a2]] of x) add(o, e2, c * c2, ['cualidad+', a, a2]); } return o;
  }
  _frases(i) { const o = M([i, [1, NUL]]); for (const [e, [c, a]] of this.alt(this.p('FP', i), this.p('circ', i))) for (const [e2, [c2, a2]] of this.p('frases', e)) add(o, e2, c * c2, isNul(a2) ? ['frases', a] : ['frases', a, ...a2.slice(1)]); return o; }
  _FV(i) {
    if (this.cl(i) !== 'E') return M(); const m = this.mk(i), v = ['verbo', this.w(i)], o = M(), ini = M([i + 1, [1, NUL]]);
    if (!m.includes('b')) for (const [e, [c, a]] of this.p('FC', i + 1)) ini.set(e, [c, ['modo', a]]);
    const g = i + 1 + (FOCO.has(this.w(i + 1)) ? 1 : 0);
    if (DEGREE.has(this.w(g))) { for (const [e, [c, a]] of this.p('FC0', g)) ini.set(e, [c, ['modo', a, ...(g > i + 1 ? [['foco', this.w(i + 1)]] : [])]]); if (!m.includes('b') || m.includes('v')) ini.delete(i + 1); }
    for (const [e, [c, mo]] of [...ini].sort((a, b) => a[0] - b[0])) { if (m.includes('v') && !isNul(mo) && this.cl(i + 1) === 'Q' && (['T', 'nom', 'K', 'N', 'W'].includes(this.cl(e)) || PRO.has(this.w(e)))) continue; for (const [e2, [c2, a2]] of this.p('args', e, m)) for (const [e3, [c3, a3]] of this.p('frases', e2)) add(o, e3, c * c2 * c3, ['FV', v, ...[mo, a2, a3].filter(x => !isNul(x))]); }
    return o;
  }
  _args(i, m) {
    let o = M(); const has = x => m.includes(x);
    if (has('c')) o = this.alt(o, this.p('contenido', i), this.when(i, this.cl(i) === 'I' || (this.w(i) === 'no' && [null, 'cierre'].includes(this.cl(i + 1))), 'dicho')); if (has('w')) o = this.alt(o, this.p('efecto', i)); if (has('v')) o = this.alt(o, this.seq(i, 'advs', 'VP')); if (has('m')) o = this.alt(o, this.p('VP', i)); if (has('b') && this.cl(i) === 'Q') o = this.alt(o, this.p('predcual', i));
    if (has('d') && (PRO.has(this.w(i)) || ['nom', 'W'].includes(this.cl(i)))) { let k = i + 1; while (this.cl(i) === 'nom' && this.cl(k) === 'nom') k++; let x = M(); if (has('c')) x = this.alt(x, this.p('contenido', k)); if (has('v')) x = this.alt(x, this.seq(k, 'advs', 'VP')); x = this.alt(x, PRO.has(this.w(k)) ? M() : this.p('FN', k, has('v') ? '' : 'n')); o = this.alt(o, this.map(x, a => ['receptor', this.w(i), a])); }
    if (has('d') && has('c') && this.w(i) === 'to') for (const [e, [c, a]] of this.p('FN1', i + 1, '')) for (const [e2, [c2, a2]] of this.p('contenido', e)) add(o, e2, c * c2, ['receptor', a, a2]);
    if ([...(has('v') ? 'tidm' : 'tidbm')].some(has) && ((!has('v') && !has('m')) || this.cl(i) !== 'E' || this.w(i + 1) === 'of')) o = this.alt(o, this.p('FN', i, 'n')); return this.alt(o, M([i, [1, NUL]]));
  }
  _contenido(i) {
    const q = this.mk(i).includes('q') && this.cl(i) === 'D', r = this.alt(this.seq(i, 'ajustesin', 'CL'), q ? this.seq(i, 'circ', 'advs', 'VP') : M(), q && [null, 'cierre'].includes(this.cl(i + 1)) ? this.p('circ', i) : M()); let o = this.map(r, a => ['contenido', a]); if (this.w(i) === 'if') o = this.alt(o, this.map(this.p('CL', i + 1), a => ['si', a]));
    for (const [e, [c, a]] of [...o]) if (this.cl(e) === 'C' && (this.w(e + 1) === 'if' || this.mk(e + 1).includes('q'))) for (const [e2, [c2, a2]] of this.p('contenido', e + 1)) add(o, e2, c * c2, ['y', a, a2]); return o;
  }
  _ajustesin(i) { const o = M([i, [1, NUL]]); for (const [e, [c, a]] of this.alt(this.p('circ', i), this.w(i) === 'if' || this.cl(i) === 'P' ? this.p('FP', i) : M())) add(o, this.cl(e) === 'cierre' ? e + 1 : e, c, ['ajuste', a]); return o; }
  _efecto(i) { if (!PRO.has(this.w(i)) && SUJ.has(this.w(i))) return M(); return this.map(PRO.has(this.w(i)) ? this.seq(i, k => this.leaf(k, 'sujeto'), 'advs', 'pred1') : this.p('CL', i), a => ['efecto', a]); }
  _FN(i, modo = 'n') { const u = this.p('FN1', i, modo), o = new Map(u); for (const [e, [c, a]] of u) { if (this.cl(e) === 'C') { for (const [e2, [c2, a2]] of this.p('FN', e + 1, modo)) add(o, e2, c * c2, ['y', a, a2]); } else if (this.w(e) === ',' && !modo.includes('c')) for (const [e2, [c2, a2]] of this.p('lista', e + 1, modo)) add(o, e2, c * c2, ['y', a, a2]); } return o; }
  _lista(i, modo) { const o = M(); for (const [e, [c, a]] of this.p('FN1', i, modo)) { const x = this.w(e) === ',' ? e + 1 : e; if (this.cl(x) === 'C') for (const [e2, [c2, a2]] of this.p('FN1', x + 1, modo)) add(o, e2, c * c2, ['y', a, a2]); if (x > e) for (const [e2, [c2, a2]] of this.p('lista', x, modo)) add(o, e2, c * c2, ['y', a, a2]); } return o; }
  _FN1(i, modo = 'n') {
    const c = this.cl(i), w = this.w(i), corto = modo.includes('c'); let n;
    if (FOCO.has(w) || (w === 'no' && i && ['C', 'cierre'].includes(this.cl(i - 1)))) return this.map(this.p('FN1', i + 1, modo), a => ['foco', w, a]);
    if (PRO.has(w)) { n = M([i + 1, [1, ['pron', w]]]); return corto ? n : this.tails(n, modo); }
    if (w === 'name_mark') { if (i + 1 >= this.n) return M(); const o = M([i + 2, [1, ['nombre', this.w(i + 1)]]]); let f = null; for (let k = i + 2; k < this.n; k++) if (this.w(k) === 'closer') { f = k; break; } if (f) { const a = ['nombre']; for (let k = i + 1; k < f; k++) a.push(this.w(k)); o.set(f + 1, [1, a]); } return o; }
    if (c === 'E') { if (modo.includes('f') && this.w(i + 1) !== 'of') return this.map(this.seq(i, 'advs', 'VP'), a => ['evento', a]); if (!modo.includes('n') && !modo.includes('f')) return M(); n = this.leaf(i, 'nucleo'); }
    else if (c === 'Q') return modo.includes('f') ? this.p('causa', i) : M(); else if (c === 'A' || w === 'no') return modo.includes('f') ? this.map(this.seq(i, 'advs', 'VP'), a => ['evento', a]) : M();
    else if (c === 'N' || w === 'nth') n = this.p('numero', i); else if (c === 'nom') n = this.leaf(i, 'nombre'); else if (['T', 'K', 'W'].includes(c)) n = this.leaf(i, 'nucleo'); else return M();
    const o = M();
    for (const [e, [k, a]] of n) { const ms = !['K', 'N'].includes(c) || (!['T', 'nom'].includes(this.cl(e)) && !PRO.has(this.w(e))) ? this.p('mods', e) : M([e, [1, NUL]]); for (const [e2, [k2, a2]] of ms) add(o, e2, k * k2, ['FN', a, ...(isNul(a2) ? [] : a2.slice(1))]); if (c === 'E' && this.cl(e) === 'E') for (const [e2, [k2, a2]] of this.p('FN1', e, 'nc')) add(o, e2, k * k2, ['FN', a, ['de qué', a2]]); }
    return corto ? o : this.tails(o, modo);
  }
  tails(n, modo) { const o = new Map(n); for (const [e, [c, a]] of n) for (const [e2, [c2, a2]] of this.p('colas', e, modo.includes('s'))) if (e2 > e) add(o, e2, c * c2, a[0] === 'FN' ? [...a, ...a2.slice(1)] : ['FN', a, ...a2.slice(1)]); return o; }
  _colas(i, suj) { const o = M([i, [1, ['colas']]]); let r = M(); if (this.w(i) === 'of') for (const [e, [c, a]] of this.p('FN1', i + 1, 'n')) add(r, e, c, ['de', a]); else if (REL.has(this.w(i)) || this.w(i) === 'CO') r = this.p('RELATIVA', i); else if (suj && ['P', 'D'].includes(this.cl(i))) r = this.alt(this.p('FP', i), this.p('circ', i));
    for (const [e, [c, a]] of r) for (const e1 of this.cl(e) === 'cierre' && e + 1 < this.n ? [e, e + 1] : [e]) { if (e1 > e && !this.closes(e1)) continue; for (const [e2, [c2, a2]] of this.p('colas', e1, suj)) add(o, e2, c * c2, ['colas', a, ...a2.slice(1)]); } return o; }
  closes(j) { return LIG.has(this.w(j)) || ['E', 'A', 'P', 'D', 'C'].includes(this.cl(j)) || ['of', 'CO'].includes(this.w(j)) || REL.has(this.w(j)); }
  _RELATIVA(i) { return this.w(i) === 'CO' ? this.seq(i + 1, 'ajustesin', 'CL') : this.seq(i, k => this.leaf(k, 'rel'), 'PRED'); }
  _mods(i) { const o = M([i, [1, NUL]]); for (const [e, [c, a]] of this.p('mod', i)) for (const [e2, [c2, a2]] of this.p('mods', e)) add(o, e2, c * c2, ['mods', a, ...(isNul(a2) ? [] : a2.slice(1))]); return o; }
  _mod(i) { const c = this.cl(i), w = this.w(i); if (c === 'T' || c === 'nom') return this.leaf(i, 'mod'); if (PRO.has(w)) return this.leaf(i, 'dueño'); if (c === 'Q') return this.p('FC', i); if (c === 'N' || w === 'nth') return this.p('numero', i); if (c === 'K') return this.p('FC0', i); if (c === 'W') return this.leaf(i, 'cual'); if (w === 'no') return this.leaf(i, 'ninguno'); return M(); }
  _numero(i) { const j = this.w(i) === 'nth' ? i + 1 : i; let k = j; while (this.cl(k) === 'N' && this.w(k) !== 'nth') k++; const p = []; for (let x = j; x < k; x++) p.push(this.w(x)); if (!p.length) return M(); if (p.length > 1 && !p.every(x => DIG.includes(x))) { try { readNumber(p); } catch (e) { return M(); } } return M([k, [1, ['numero', ...(j > i ? ['nth'] : []), ...p]]]); }
  words(a, b) { const o = []; for (let k = a; k < b; k++) o.push(this.w(k)); return o; }
  _FC(i) { if (this.cl(i) !== 'Q') return M(); let j = i + 1; while (DEGREE.has(this.w(j))) j++; const r = this.compared(j, ['cualidad', ...this.words(i, j)]), o = new Map(r); for (const [e, [c, a]] of r) if (this.cl(e) === 'C' && this.cl(e + 1) === 'Q') for (const [e2, [c2, a2]] of this.p('FC', e + 1)) add(o, e2, c * c2, ['y', a, a2]); return o; }
  _FC0(i) { if (this.cl(i) !== 'K') return M(); let j = i + 1; while (DEGREE.has(this.w(j))) j++; return this.compared(j, ['cantidad', ...this.words(i, j)]); }
  compared(j, b) { if (['more', 'less'].includes(this.w(j - 1)) && this.w(j) === 'from') { const r = this.p('FN1', j + 1, 'n'); if (r.size) return this.map(r, a => [...b, ['que', a]]); } return M([j, [1, b]]); }
  _FP(i) {
    if (FOCO.has(this.w(i)) || (this.w(i) === 'no' && i && ['C', 'cierre'].includes(this.cl(i - 1)))) return this.map(this.alt(this.p('FP', i + 1), this.p('circ', i + 1)), a => ['foco', this.w(i), a]); if (this.cl(i) !== 'P') return M();
    const m = this.mk(i), p = ['enlace', this.w(i)]; let r = M(); if (m.includes('c')) r = this.alt(r, this.p('contenido', i + 1)); if (m.includes('w')) r = this.alt(r, this.p('efecto', i + 1)); r = this.alt(r, this.p('FN', i + 1, 'f'), ['like', 'because'].includes(this.w(i)) ? this.p('FC', i + 1) : M());
    const o = this.map(r, a => ['FP', p, a]); if (!ALWAYS_WITH.has(this.w(i))) add(o, i + 1, 1, ['FP', p]); return o;
  }
}
const ASKING = S('q what who where when why how');
function sentences(g) {
  const o = []; let a = [], st = []; const push = (x, q) => { while (x.length && x[0] === ',') x = x.slice(1); while (x.length && x[x.length - 1] === ',') x = x.slice(0, -1); if (x.length && !(x.length === 1 && x[0] === '"Q"')) o.push({words: x, question: q}); };
  for (const t of g.trim().split(/\s+/)) {
    if (t === '"' || t === '(') { if (t === '"' && st.length && st[st.length - 1][1] === '"') { if (a.length) push(a, false); a = st.pop()[0]; a.push('"Q"'); } else { st.push([a, t]); a = []; } }
    else if (t === ')') { if (a.length) push(a, false); a = st.pop()[0]; } else if (ENDS.has(t)) { if (a.length) push(a, t === '?'); a = []; } else a.push(t);
  }
  if (a.length) push(a, false); return o;
}
function parse(s) { if (s.question && !s.words.some(t => t.split('-').some(u => ASKING.has(u)))) return [0, null]; const p = new Parser(s.words), r = p.p('ORACION', 0).get(p.n); return r || [0, null]; }
const api = {SYL, RIMES, GRID, GR, PERSON, TENSE, PUN, SUJ, LIG, PRO, REL, DEGREE, D, load, head, syllabify, splitWords, countSyllables, wordErrors, ipa, sayNumber, readNumber, word, nameForm, write, read, sentences, parse, GlossError};
if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.KaisuGrammar = api;
})(typeof self !== 'undefined' ? self : this);
