/* One door for every translator, present or future. The interface asks here and never knows which engine answered.
   An engine only PROPOSES. Kaisu is written by this file: a proposal enters as a gloss or as a meaning (semantics.js), every word must be
   in the dictionary, the official grammar must accept it, and it is read back. An engine cannot add a word or a rule. See docs/en/translator.md.

   KaisuTranslator.register({id, name, kind: 'rules' | 'model', needs: 'nothing' | 'download' | 'network',
     toKaisu(text) -> [{source, candidates: [{gloss | meaning, confidence?, notes?}], error?}]   (or a promise)
     toSpanish?(gloss) -> ... })
   KaisuTranslator.translate(text, {from: 'es' | 'kaisu', engine}) -> {from, engine, sentences: [Sentence]}
   Sentence.status: 'checked'    the grammar accepts it and, read back, it says the same
                    'unchecked'  the grammar accepts it, but the reading back differs or the engine is a model: a person must review it
                    'none'       there is no translation; `problem` says why */
(function (root) { 'use strict';
const node = typeof module !== 'undefined' && module.exports, K = node ? require('./grammar.js') : root.KaisuGrammar, M = node ? require('./semantics.js') : root.KaisuMeaning, C = node ? require('./confirm.js') : root.KaisuConfirm, B = node ? require('./to-spanish.js') : root.KaisuToSpanish;
const ENGINES = new Map(), PUNCT = /^[.,?!:;()"]$/;

/* ---------- the gate */
function validate(gloss) {
  const problems = [], names = [], g = String(gloss || '').trim(); if (!g) return {ok: false, problems: [{code: 'empty', text: 'No hay nada que escribir.'}]};
  for (const t of g.split(/\s+/)) { if (PUNCT.test(t) || K.GR[t]) continue; for (const p of t.split('-')) { if (p[0] === '=') { names.push(p.replace(/=/g, '')); continue; } if (!p || !K.D.roots[p]) problems.push({code: 'not_in_dictionary', word: p, text: `«${p}» no está en el diccionario oficial.`}); } }
  if (problems.length) return {ok: false, problems};
  let sentences; try { sentences = K.sentences(g); } catch (e) { return {ok: false, problems: [{code: 'grammar', text: e.message}]}; }
  if (!sentences.length) return {ok: false, problems: [{code: 'empty', text: 'No hay ninguna oración.'}]};
  let readings = 1; for (const s of sentences) { let n = 0; try { n = K.parse(s)[0]; } catch (e) { problems.push({code: 'grammar', text: e.message}); continue; } if (!n) problems.push({code: 'grammar', text: `La gramática oficial no acepta «${s.words.join(' ')}».`}); readings = Math.max(readings, n); }
  if (problems.length) return {ok: false, problems};
  const text = K.write(g), loud = [...text.matchAll(/[\p{L}]+/gu)].map(m => m[0].toLowerCase()).filter(w => K.wordErrors(w).length && !names.length); if (loud.length) return {ok: false, problems: [{code: 'sounds', text: `No se puede pronunciar: ${loud.join(', ')}`}]};
  return {ok: true, problems, gloss: g, text, readings, names};
}
function rules(gloss) { try { const r = B.fromGloss(gloss); return {rules: [...new Set(r.flatMap(x => x.rules || []))], table: r.flatMap(x => x.table || []), back: r.every(x => x.ok) ? r.map(x => x.es).join(' ') : '', ok: r.every(x => x.ok), notes: [...new Set(r.flatMap(x => x.notes || []))]}; } catch (e) { return {rules: [], table: [], back: '', ok: false, notes: []}; } }
/* a proposal of an engine -> an option that can be shown, or the reasons to refuse it */
function admit(c, source, engine) {
  let gloss = c.gloss, meaning; if (!gloss && c.meaning) { try { gloss = M.toGloss(c.meaning); } catch (e) { return {ok: false, problems: [{code: 'meaning', text: e.message}]}; } }
  const v = validate(gloss); if (!v.ok) return v; try { meaning = M.fromGloss(v.gloss); } catch (e) { meaning = null; }
  const info = rules(v.gloss), conf = C.confirm(source, {gloss: v.gloss}), warnings = [];
  if (v.readings > 1) warnings.push({code: 'ambiguous', text: `Las palabras se podrían agrupar de ${v.readings} maneras. Vale la oficial: cada frase se une a lo último que quedó abierto.`}); if (v.names.length) warnings.push({code: 'name', words: v.names, text: `Tratado como nombre propio: ${v.names.join(', ')}.`});
  if (engine.kind === 'model') warnings.push({code: 'model', text: 'La propuso un modelo automático: puede no decir lo mismo que el original.'}); if (!conf.match) warnings.push({code: 'differs', missing: conf.missing, extra: conf.extra, text: 'Al leerla de vuelta no sale exactamente lo mismo.'});
  return {ok: true, gloss: v.gloss, text: v.text, meaning, back: conf.back || info.back, rules: info.rules, table: info.table, reading_notes: info.notes, notes: c.notes || [], readings: v.readings, confidence: c.confidence, warnings, status: conf.match && engine.kind !== 'model' ? 'checked' : 'unchecked', cost: c.cost};
}
function settle(list, engine) {
  return {from: 'es', engine: engine.id, sentences: list.map(s => {
    const seen = new Set(), options = [], refused = []; for (const c of s.candidates || []) { const a = c.admitted || admit(c, s.source, engine); if (!a.ok) { refused.push({...a, proposal: c.gloss}); continue; } if (!seen.has(a.text)) { seen.add(a.text); options.push(a); } }
    if (!options.length) return {source: s.source, status: 'none', options: [], refused, unknown: s.unknown || [], problem: s.error || (refused.length ? 'La propuesta no cumple las reglas oficiales: ' + refused[0].problems[0].text : 'No hay traducción.')};
    return {source: s.source, status: options[0].status, options, refused, unknown: []};
  })};
}
const then = (v, f) => v && typeof v.then === 'function' ? v.then(f) : f(v);
function fromKaisu(text, engine) {
  const list = B.translate(text); return {from: 'kaisu', engine: engine.id, sentences: list.map(r => {
    if (!r.ok) return {source: r.text || text, status: 'none', options: [], problem: r.error, unknown: r.unknown || []};
    let meaning = null; try { meaning = M.fromGloss(r.gloss + (/[.?!]$/.test(r.gloss) ? '' : r.text && /\?$/.test(r.text) ? ' ?' : ' .')); } catch (e) { /* the table is enough */ }
    const warnings = r.readings > 1 ? [{code: 'ambiguous', text: `Las palabras se podrían agrupar de ${r.readings} maneras. Vale la oficial: cada frase se une a lo último que quedó abierto.`}] : [];
    return {source: r.text, status: 'checked', unknown: [], options: [{text: r.es, gloss: r.gloss, meaning, table: r.table, rules: r.rules, notes: [], reading_notes: r.notes, readings: r.readings, warnings, status: 'checked'}]};
  })};
}
function register(e) { if (!e || !e.id || typeof e.toKaisu !== 'function') throw new Error('an engine needs an id and toKaisu'); ENGINES.set(e.id, {kind: 'model', needs: 'nothing', name: e.id, ...e}); return e.id; }
function translate(text, {from = 'es', engine = 'rules'} = {}) { const e = ENGINES.get(engine); if (!e) throw new Error('unknown engine: ' + engine); if (!String(text).trim()) return {from, engine, sentences: []}; if (from === 'kaisu') return fromKaisu(text, e); return then(e.toKaisu(text), l => settle(l, e)); }

/* ---------- the official engine: rules only, no network, no cost */
register({id: 'rules', name: 'Reglas oficiales', kind: 'rules', toKaisu: text => C.translate(text).map(r => r.ok ? {source: r.es, candidates: r.options.map(o => ({gloss: o.gloss, notes: o.notes, cost: o.cost}))} : {source: r.es, candidates: [], error: r.error, unknown: r.unknown || []})});
const api = {register, translate, validate, engines: () => [...ENGINES.values()].map(({id, name, kind, needs}) => ({id, name, kind, needs}))}; root.KaisuTranslator = api; if (node) module.exports = api;
})(typeof self !== 'undefined' ? self : globalThis);
