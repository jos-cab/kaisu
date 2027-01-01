/* What a page needs to know about translation: one function. Which engine answers, and where it runs, is decided here.
   translate(text, {from: 'es' | 'kaisu', engine}) -> the format described in docs/en/translator.md */
let worker = null, n = 0; const wait = new Map();
function start() {
  if (worker) return worker; worker = new Worker(new URL('worker.js', import.meta.url));
  worker.onmessage = e => { const w = wait.get(e.data.id); if (!w) return; wait.delete(e.data.id); clearTimeout(w.t); e.data.ok ? w.ok(e.data.result) : w.no(Object.assign(new Error(e.data.error), {code: 'engine'})); if (!e.data.ok && /^data |fetch/i.test(e.data.error)) reset(); };
  worker.onerror = e => { e.preventDefault(); for (const w of wait.values()) { clearTimeout(w.t); w.no(Object.assign(new Error('load'), {code: 'load'})); } wait.clear(); reset(); }; return worker;
}
function reset() { worker?.terminate(); worker = null; }
const call = (m, limit) => new Promise((ok, no) => { const id = ++n, t = setTimeout(() => { wait.delete(id); reset(); no(Object.assign(new Error('time'), {code: 'time'})); }, limit); wait.set(id, {ok, no, t}); start().postMessage({id, ...m}); });
export const warm = () => { try { start(); } catch { /* it will be reported when used */ } };
export const engines = () => call({text: null}, 20000);
export const translate = (text, {from = 'es', engine = 'rules'} = {}) => call({text, from, engine}, 25000);
