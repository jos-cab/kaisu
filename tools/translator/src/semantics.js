/* The meaning of a sentence as data, between the two languages. It is built from the tree of the official parser and adds nothing:
   the same participants, relations, predicates, negation, quantity, time, modifiers and clauses that the grammar of Kaisu already has.
   fromGloss(gloss) -> text        toGloss(text) -> gloss, always re-read by the parser
   Every node is {type, ...}. Separators of the source are kept in `mark`; a writer that has no marks may leave them out. See docs/en/translator.md. */
(function (root) { 'use strict';
const node = typeof module !== 'undefined' && module.exports, K = node ? require('./grammar.js') : root.KaisuGrammar;
const VERSION = 1, TIME = {I: 'present', A: 'past', U: 'future', E: 'conditional'}, LETTER = {present: 'I', past: 'A', future: 'U', conditional: 'E'};
const PERSON = {M: 'first', T: 'second', L: 'third', D: 'first_plural', G: 'third_plural', C: 'relative'}, CODE = Object.fromEntries(Object.entries(PERSON).map(([a, b]) => [b, a]));
const JOIN = () => new Set(Object.values(K.D.roots).filter(r => r.class === 'C').map(r => r.id)), SEP = new Set([',', 'closer']);
const nul = a => !a || (a.length === 1 && a[0] === '-'), clean = o => { for (const k in o) if (o[k] === undefined || o[k] === null || (Array.isArray(o[k]) && !o[k].length)) delete o[k]; return o; };
class MeaningError extends Error {}

/* ---------- tree -> meaning. The tree keeps the words in order, so a cursor over the words recovers what it leaves out. */
class Reader {
  constructor(words) { this.t = words; this.i = 0; this.skipped = []; this.join = JOIN(); }
  eat(w) { while (this.i < this.t.length && this.t[this.i] !== w) { const x = this.t[this.i]; if (!SEP.has(x) && !this.join.has(x)) throw new MeaningError(`«${x}» does not fit before «${w}»`); this.skipped.push(x); this.i++; } if (this.i >= this.t.length) throw new MeaningError(`«${w}» not found`); this.i++; return w; }
  /* what stood between two parts: a separator and a joining word */
  between(f) { const keep = this.skipped; this.skipped = []; const v = f(), s = this.skipped; this.skipped = keep; return {v, mark: s.find(x => SEP.has(x)), join: s.find(x => this.join.has(x))}; }
  part(f) { const b = this.between(f); if (b.mark) b.v.mark = b.mark; if (b.join) b.v.join = b.join; return b.v; }
  subject(w) { this.eat(w); return {type: 'person', person: PERSON[w[0]]}; }
  sentence(tree, question, readings) {
    let a = tree[1], asked = false; if (a[0] === 'pregunta') { asked = true; a = a[1]; }
    const o = {type: 'sentence', question: question || undefined, asks_if: asked || undefined, opener: nul(a[0]) ? undefined : this.eat(a[0][1]), units: []};
    let c = a[1]; while (c[0] === 'sigue') { const u = c[1]; o.units.push({mark: '', ...this.part(() => this.unit(u))}); c = c[2]; } o.units.push({mark: '', ...this.part(() => this.unit(c))}); if (asked) this.eat('q');
    if (this.i !== this.t.length) { const rest = this.t.slice(this.i); if (!rest.every(x => SEP.has(x))) throw new MeaningError('words left: ' + rest.join(' ')); }
    o.ambiguity = readings > 1 ? {readings} : undefined; return clean(o);
  }
  unit(a) {
    if (a[0] === 'aparte') { const u = this.unit(a[1]), x = {type: 'aside', relations: this.relations(a[2])}; (u.asides = u.asides || []).push(x); return u; }
    if (a[0] === 'fragmento') return clean({type: 'fragment', value: this.any(a[1]), about: a[2] ? this.part(() => this.entity(a[2])) : undefined});
    const setting = []; let s = a[0]; while (!nul(s)) { const x = s; setting.push(this.part(() => this.any(x[1]))); s = x[2]; } const b = this.between(() => this.clause(a[1])), u = b.v; if (setting.length) { u.setting = setting; u.gap = b.mark || ''; } else { if (b.mark) u.mark = b.mark; if (b.join) u.join = b.join; } return clean(u);
  }
  any(a) { switch (a[0]) { case 'interj': return {type: 'interjection', id: this.eat(a[1])}; case 'circ': return {type: 'circumstance', id: this.eat(a[1])}; case 'FP': return this.relation(a); case 'foco': { const id = this.eat(a[1]), v = this.any(a[2]); v.focus = [id, ...(v.focus || [])]; return v; } case 'cualidad': case 'cantidad': return this.quality(a); case 'y': return ['cualidad', 'y'].includes(a[1][0]) && this.isQuality(a) ? this.quality(a) : this.entity(a); default: return this.entity(a); } }
  isQuality(a) { return a[0] === 'y' ? this.isQuality(a[1]) : a[0] === 'cualidad'; }
  clause(a) {
    if (a[0] === 'orden') { const p = this.predicate(a[1][0], a[1][1]); return {type: 'clause', mood: 'order', predicate: p}; }
    if (a[0] === 'deseo') { const s = this.subject(a[1][0][1]); return {type: 'clause', mood: 'wish', subject: s, predicate: this.predicate(a[1][1], a[1][2])}; }
    const x = a[1]; if (x.length === 3) { const s = this.entity(x[0]); const b = this.between(() => this.eat(x[1][1])); return clean({type: 'clause', mood: 'statement', subject: s, linkMark: b.mark, time: TIME[x[1][1][1]], predicate: this.pred(x[2])}); }
    if (typeof x[0][1] === 'string') { const s = this.subject(x[0][1]); return {type: 'clause', mood: 'statement', subject: s, time: TIME[x[0][1][1]], predicate: this.pred(x[1])}; }
    return {type: 'clause', mood: 'statement', subject: this.entity(x[0][1]), predicate: this.pred(x[1])};                         // no person word: the time is not said
  }
  pred(a) { const x = a[0] === 'PRED' ? a[1] : a; if (x[0] !== 'y') return this.predicate(x[0], x[1]); const first = this.predicate(x[1][0], x[1][1]), then = this.part(() => this.pred(x[2])); return {type: 'predicates', items: [first, ...(then.type === 'predicates' ? (then.items[0].join = then.join, then.items) : [then])]}; }
  adverbs(a) { return nul(a) ? [] : a.slice(1).map(w => this.eat(w)); }
  predicate(advs, a) {
    const av = this.adverbs(advs), head = {negated: av.includes('no') || undefined, adverbs: av};
    if (a[0] === 'FV') return clean({type: 'event', ...head, ...this.event(a)});
    if (a[0] === 'cualidad+') { const q = this.quality(a[1]), x = a[2]; return clean({type: 'quality_of', ...head, quality: q, ...(x[0] === 'contenido' || x[0] === 'si' || x[0] === 'y' ? {content: this.content(x)} : x.length === 2 && x[1][0] === 'FV' ? {action: this.predicate(x[0], x[1])} : {object: this.entity(x[0]), relations: this.relations(x[1])})}); }
    if (a.length === 3 && this.isQuality(a[0])) return clean({type: 'cause', ...head, quality: this.quality(a[0]), object: this.entity(a[1]), relations: this.relations(a[2])});
    const [x, r] = a, t = x[0], v = this.isQuality(x) ? {type: 'state', quality: this.quality(x)} : t === 'cantidad' ? {type: 'state', quality: this.quality(x)} : t === 'FP' || t === 'foco' && ['FP', 'circ'].includes(x[2][0]) ? {type: 'place', relation: this.any(x)} : t === 'circ' ? {type: 'place', relation: this.any(x)} : t === 'de' ? (this.eat('of'), {type: 'belonging', owner: this.entity(x[1])}) : {type: 'identity', entity: this.entity(x)};
    return clean({...v, ...head, relations: this.relations(r)});
  }
  relations(a) { return nul(a) ? [] : a.slice(1).map(x => this.part(() => this.any(x))); }
  event(a) {
    const o = {event: this.eat(a[1][1])};
    for (const x of a.slice(2)) {
      if (x[0] === 'modo') { if (x[2]) o.manner_focus = this.eat(x[2][1]); o.manner = this.quality(x[1]); }
      else if (x[0] === 'frases') o.relations = this.relations(x);
      else this.object(x, o);
    }
    return o;
  }
  object(x, o) {
    switch (x[0]) {
      case 'contenido': case 'si': o.content = this.content(x); break;
      case 'dicho': o.said = this.eat(x[1]); break;
      case 'efecto': o.effect = this.effect(x[1]); break;
      case 'FV': o.action = clean({type: 'event', ...this.event(x)}); break;
      case 'receptor': if (Array.isArray(x[1])) { this.eat('to'); o.receiver = this.entity(x[1]); o.receiver.to = true; } else { const names = [this.eat(x[1])]; while (x[1][0] === '=' && this.t[this.i] && this.t[this.i][0] === '=') names.push(this.eat(this.t[this.i])); o.receiver = K.PRO.has(x[1]) ? {type: 'person', person: PERSON[x[1][0]]} : x[1][0] === '=' ? {type: 'name', names} : {type: 'entity', head: this.concept(x[1])}; } this.object(x[2], o); break;
      case 'y': if (['contenido', 'si', 'y'].includes(x[1][0]) && this.isContent(x)) o.content = this.content(x); else o.object = this.entity(x); break;
      case 'cualidad+': o.becomes = this.predicate(['-'], x); break;
      default:
        if (Array.isArray(x[0])) { if (x.length === 3) o.becomes = this.predicate(['-'], x); else if (x[1][0] === 'FV' || (x[1].length === 3 && Array.isArray(x[1][0]))) o.action = this.predicate(x[0], x[1]); else o.becomes = this.predicate(['-'], x); }
        else o.object = this.entity(x);
    }
  }
  isContent(a) { return a[0] === 'y' ? this.isContent(a[1]) : a[0] === 'contenido' || a[0] === 'si'; }
  content(a) {
    if (a[0] === 'y') { const x = this.content(a[1]), y = this.part(() => this.content(a[2])); return {type: 'contents', items: [x, ...(y.type === 'contents' ? y.items : [y])]}; }
    if (a[0] === 'si') { this.eat('if'); return {type: 'content', whether: true, clause: this.clause(a[1])}; }
    const x = a[1]; if (x[0] === 'circ') return {type: 'content', asks: this.any(x)}; if (x.length === 3) return {type: 'content', asks: this.any(x[0]), action: this.predicate(x[1], x[2])};
    const set = nul(x[0]) ? undefined : this.any(x[0][1]), b = this.between(() => this.clause(x[1])), c = b.v; if (set) { c.setting = [set]; c.gap = b.mark || ''; } return {type: 'content', clause: c};
  }
  effect(a) { if (a[0] === 'CL') return this.clause(a); return {type: 'clause', mood: 'effect', subject: this.subject(a[0][1]), predicate: this.predicate(a[1], a[2])}; }
  relation(a) { const o = {type: 'relation', id: this.eat(a[1][1])}, v = a[2]; if (v) { if (this.isContent(v)) o.content = this.content(v); else if (v[0] === 'efecto') o.effect = this.effect(v[1]); else if (this.isQuality(v)) o.quality = this.quality(v); else o.entity = this.entity(v); } return o; }
  quality(a) {
    if (a[0] === 'y') { const x = this.quality(a[1]), y = this.part(() => this.quality(a[2])); return {type: 'qualities', items: [x, ...(y.type === 'qualities' ? (y.items[0].join = y.join, y.items) : [y])]}; }
    const o = {type: a[0] === 'cantidad' ? 'quantity' : 'quality', id: this.eat(a[1]), degree: []}; for (const x of a.slice(2)) if (typeof x === 'string') o.degree.push(this.eat(x)); else { this.eat('from'); o.than = this.entity(x[1]); } return clean(o);
  }
  concept(w) { return w[0] === '=' ? {kind: 'name', id: w} : K.D.roots[K.head(w)] && K.D.roots[K.head(w)].class === 'W' ? {kind: 'question', id: w} : {kind: 'concept', id: w}; }
  entity(a) {
    switch (a[0]) {
      case 'y': { const x = this.entity(a[1]), y = this.part(() => this.entity(a[2])); return {type: 'group', items: [x, ...(y.type === 'group' && !y.focus ? (Object.assign(y.items[0], clean({join: y.join, mark: y.mark || ''})), y.items) : [{mark: '', ...y}])]}; }
      case 'foco': { const id = this.eat(a[1]), v = this.entity(a[2]); v.focus = [id, ...(v.focus || [])]; return v; }
      case 'pron': this.eat(a[1]); return {type: 'person', person: PERSON[a[1][0]]};
      case 'nombre': { const marked = this.t[this.i] === 'name_mark' || (SEP.has(this.t[this.i]) && this.t[this.i + 1] === 'name_mark'); if (marked) this.eat('name_mark'); const n = a.slice(1).map(w => this.eat(w)), o = {type: 'name', names: n}; if (marked) { o.marked = true; if (n.length > 1 || this.t[this.i] === 'closer') { if (this.t[this.i] === 'closer') { this.i++; o.closed = true; } } } return o; }
      case 'evento': return {type: 'happening', predicate: this.predicate(a[1][0], a[1][1])};
      case 'FN': { const h = a[1], o = h[0] === 'pron' || h[0] === 'nombre' && h.length > 2 ? this.entity(h) : {type: 'entity', head: h[0] === 'numero' ? this.number(h) : (this.eat(h[1]), this.concept(h[1]))}; for (const x of a.slice(2)) { const m = this.part(() => this.modifier(x)); (o.modifiers = o.modifiers || []).push(m); } return o; }
      case 'numero': return {type: 'entity', head: this.number(a)};
      default: if (Array.isArray(a[0]) && a.length === 3) return {type: 'happening', predicate: this.predicate(['-'], a)}; throw new MeaningError('unknown part: ' + JSON.stringify(a).slice(0, 60));
    }
  }
  number(a) { let w = a.slice(1); const o = {kind: 'number', digits: []}; if (w[0] === 'nth') { this.eat('nth'); o.kind = 'order'; w = w.slice(1); } o.digits = w.map(x => this.eat(x)); return o; }
  modifier(x) {
    switch (x[0]) {
      case 'mod': return {type: 'kind', id: this.eat(x[1])}; case 'dueño': this.eat(x[1]); return {type: 'owner', person: PERSON[x[1][0]]}; case 'cual': return {type: 'which', id: this.eat(x[1])}; case 'ninguno': return {type: 'none', id: this.eat(x[1])};
      case 'numero': { const n = this.number(x); return {type: n.kind, digits: n.digits}; } case 'cualidad': case 'cantidad': return this.quality(x); case 'y': return this.quality(x);
      case 'de': this.eat('of'); return {type: 'of', entity: this.entity(x[1])}; case 'de qué': return {type: 'about', entity: this.entity(x[1])}; case 'FP': case 'circ': case 'foco': return this.any(x);
      case 'RELATIVA': { const r = x[1]; if (r[0][0] === 'rel') { this.eat(r[0][1]); return {type: 'relative', role: 'subject', time: TIME[r[0][1][1]], predicate: this.pred(r[1])}; } this.eat('CO'); const set = nul(r[0]) ? undefined : this.any(r[0][1]), b = this.between(() => this.clause(r[1])), c = b.v; if (set) { c.setting = [set]; c.gap = b.mark || ''; } return {type: 'relative', role: 'other', clause: c}; }
      default: throw new MeaningError('unknown modifier: ' + x[0]);
    }
  }
}

/* ---------- meaning -> words */
const flat = (...x) => x.flat(Infinity).filter(y => y !== undefined && y !== null && y !== ''), lead = o => [o.mark, o.join], foc = o => o.focus || [];
const W = {
  sentence: o => flat(o.opener, o.units.map((u, i) => [i && u.mark === undefined ? ',' : '', say(u)]), o.asks_if && 'q'),
  clause: o => flat(lead(o), (o.setting || []).map(say), o.setting && (o.gap === undefined ? ',' : o.gap), W.subject(o), say(o.predicate), (o.asides || []).map(say)),
  subject: o => { if (o.mood === 'order') return []; const s = o.subject, t = LETTER[o.time]; if (o.mood === 'wish' || o.mood === 'effect') return CODE[s.person] + 'O'; if (!t) return say(s); if (s.type === 'person' && !s.modifiers && !s.focus) return CODE[s.person] + t; return [say(s), o.linkMark, 'L' + t]; },
  predicates: o => flat(lead(o), o.items.map(say)),
  head: o => { const a = o.adverbs || []; return o.negated && !a.includes('no') ? ['no', ...a] : a; },
  event: o => flat(lead(o), W.head(o), o.event, o.manner_focus, o.manner && say(o.manner), o.receiver && [o.receiver.to ? 'to' : '', say(o.receiver)], o.said, o.content && say(o.content), o.effect && say(o.effect), o.action && say(o.action), o.becomes && say(o.becomes), o.object && say(o.object), (o.relations || []).map(say)),
  state: o => flat(lead(o), W.head(o), say(o.quality), (o.relations || []).map(say)), place: o => flat(lead(o), W.head(o), say(o.relation), (o.relations || []).map(say)),
  belonging: o => flat(lead(o), W.head(o), 'of', say(o.owner), (o.relations || []).map(say)), identity: o => flat(lead(o), W.head(o), say(o.entity), (o.relations || []).map(say)),
  quality_of: o => flat(lead(o), W.head(o), say(o.quality), o.content && say(o.content), o.action && say(o.action), o.object && say(o.object), (o.relations || []).map(say)), cause: o => flat(lead(o), W.head(o), say(o.quality), say(o.object), (o.relations || []).map(say)),
  aside: o => flat(o.relations[0].mark ? '' : ',', o.relations.map(say)), fragment: o => flat(lead(o), say(o.value), o.about && [o.about.mark ? '' : ',', say(o.about)], (o.asides || []).map(say)),
  interjection: o => flat(lead(o), o.id), circumstance: o => flat(lead(o), foc(o), o.id),
  relation: o => flat(lead(o), foc(o), o.id, o.content && say(o.content), o.effect && say(o.effect), o.quality && say(o.quality), o.entity && say(o.entity)),
  content: o => flat(lead(o), o.whether && 'if', o.asks && say(o.asks), o.clause && say(o.clause), o.action && say(o.action)), contents: o => flat(lead(o), o.items.map(say)),
  quality: o => flat(lead(o), o.id, o.degree, o.than && ['from', say(o.than)]), quantity: o => W.quality(o), qualities: o => flat(lead(o), o.items.map(say)),
  person: o => flat(lead(o), foc(o), CODE[o.person] + 'O', (o.modifiers || []).map(say)), name: o => flat(lead(o), foc(o), o.marked && 'name_mark', o.names, o.closed && 'closer', (o.modifiers || []).map(say)),
  group: o => flat(lead(o), foc(o), o.items.map((x, i) => [o.items.length > 2 && i && x.mark === undefined ? ',' : '', say(x)])), happening: o => flat(lead(o), foc(o), say(o.predicate)),
  entity: o => flat(lead(o), foc(o), o.head.digits ? [o.head.kind === 'order' && 'nth', o.head.digits].filter(Boolean) : o.head.id, (o.modifiers || []).map(say)),
  kind: o => flat(lead(o), o.id), owner: o => flat(lead(o), CODE[o.person] + 'O'), which: o => flat(lead(o), o.id), none: o => flat(lead(o), o.id), number: o => flat(lead(o), o.digits), order: o => flat(lead(o), 'nth', o.digits), of: o => flat(lead(o), 'of', say(o.entity)), about: o => flat(lead(o), say(o.entity)),
  relative: o => flat(lead(o), o.role === 'subject' ? ['C' + LETTER[o.time], say(o.predicate)] : ['CO', say(o.clause)]),
};
function say(o) { if (!W[o.type]) throw new MeaningError('unknown type: ' + o.type); return W[o.type](o); }

/* ---------- whole texts. A quotation stands in its sentence as the word "Q" and its sentences are kept in `quotes`; a remark in brackets, in `notes`. */
function split(t, i, close) {
  const out = []; let a = [], quotes = [], notes = []; const trim = x => { while (x.length && x[0] === ',') x = x.slice(1); while (x.length && x[x.length - 1] === ',') x = x.slice(0, -1); return x; };
  const push = end => { const w = trim(a); if (w.length) out.push({words: w, question: end === '?', end, quotes, notes}); else if (notes.length) out.push({words: [], quotes, notes, end}); a = []; quotes = []; notes = []; };
  for (; i < t.length; i++) { const x = t[i]; if (x === close) break; if (x === '"' || x === '(') { const r = split(t, i + 1, x === '"' ? '"' : ')'); i = r.i; if (x === '"') { a.push('"Q"'); quotes.push(r.out); } else notes.push({at: a.length, sentences: r.out}); } else if (/^[.?!:;]$/.test(x)) push(x); else a.push(x); }
  push(close === '"' && a[a.length - 1] === ',' ? ',' : ''); return {out, i};
}
function build(s) {
  const inner = {quotes: s.quotes.map(q => q.map(build)), notes: s.notes.map(n => ({at: n.at, sentences: n.sentences.map(build)}))}; let o;
  if (!s.words.length || (s.words.length === 1 && s.words[0] === '"Q"')) o = {type: 'sentence', units: []};
  else { const [n, tree] = K.parse(s); if (!n) throw new MeaningError('the grammar rejects: ' + s.words.join(' ')); o = new Reader(s.words).sentence(tree, s.question, n); }
  return clean({...o, ...inner, end: s.end});
}
function fromGloss(gloss) { return {type: 'text', format: VERSION, language: 'kaisu', sentences: split(gloss.trim().split(/\s+/), 0, null).out.map(build)}; }
function sentenceWords(s) {
  const own = s.units && s.units.length ? W.sentence(s) : s.quotes ? ['"Q"'] : []; let q = 0; const at = Object.fromEntries((s.notes || []).map(n => [n.at, n])), out = [];
  own.forEach((w, i) => { if (at[i]) out.push('(', textWords(at[i].sentences), ')'); out.push(w === '"Q"' ? ['"', textWords((s.quotes || [])[q++] || []), '"'] : w); }); for (const n of s.notes || []) if (n.at >= own.length) out.push('(', textWords(n.sentences), ')');
  return flat(out, s.end === undefined ? (s.question ? '?' : '.') : s.end);
}
const textWords = l => l.map(sentenceWords);
/* Writes the meaning and reads the result again: what comes back must be the same meaning, or nothing is returned. */
function toGloss(text) { const out = flat(textWords(text.sentences)).join(' '), again = fromGloss(out); if (!same(again, text)) throw new MeaningError('the written sentence does not mean the same: ' + out); return out; }
const DROP = new Set(['mark', 'gap', 'linkMark', 'ambiguity', 'end', 'closed', 'format', 'language']), bare = x => Array.isArray(x) ? x.map(bare) : x && typeof x === 'object' ? Object.fromEntries(Object.keys(x).filter(k => !DROP.has(k) && x[k] !== undefined).sort().map(k => [k, bare(x[k])])) : x;
const same = (a, b) => JSON.stringify(bare(a)) === JSON.stringify(bare(b));
/* every node, parents first */
function walk(o, f, path = []) { if (Array.isArray(o)) return o.forEach((x, i) => walk(x, f, [...path, i])); if (!o || typeof o !== 'object') return; if (o.type) f(o, path); for (const k in o) walk(o[k], f, [...path, k]); }
const api = {VERSION, fromGloss, toGloss, same, walk, say: o => flat(say(o)).join(' '), MeaningError, PERSON, CODE, TIME, LETTER}; root.KaisuMeaning = api; if (node) module.exports = api;
})(typeof self !== 'undefined' ? self : globalThis);
