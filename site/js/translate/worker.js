/* The translator lives here, away from the page, so that a long sentence never stops it. */
importScripts('grammar.js', 'names.js', 'spanish.js', 'to-kaisu.js', 'to-spanish.js', 'confirm.js', 'semantics.js', 'engine.js');
const ready = fetch('../../data/translator.json').then(r => { if (!r.ok) throw new Error('data ' + r.status); return r.json(); }).then(d => { KaisuGrammar.load(d); KaisuFromSpanish.init(d); KaisuToSpanish.init(d); });
onmessage = async e => { const {id, text, from, engine} = e.data; try { await ready; postMessage({id, ok: true, result: text === null ? KaisuTranslator.engines() : await KaisuTranslator.translate(text, {from, engine})}); } catch (x) { postMessage({id, ok: false, error: String(x && x.message || x)}); } };
