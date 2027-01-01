/* The translator page. It knows the format of an answer, never the engine. */
import {$, esc, root, arm, say} from '../app.js';
import {loadSigns, svg} from '../signs.js';
import {translate, warm} from './client.js';
const f = $('.tr'), t = $('#text'), res = $('.res'), det = $('.detail'), from = $('.from'), to = $('.to'), NAME = {es: 'Español', kaisu: 'Kaisu'}; let turn = 0;
const STATE = {checked: ['ok', 'Verificada', 'La gramática la acepta y, leída de vuelta, dice lo mismo.'], unchecked: ['warn', 'Sin verificar', 'Es gramatical, pero leída de vuelta no dice exactamente lo mismo. Revísala.'], none: ['none', 'No traducida', '']};
const dir = d => { f.dataset.dir = d; from.textContent = NAME[d]; to.textContent = NAME[d === 'es' ? 'kaisu' : 'es']; t.placeholder = d === 'es' ? 'Escribe una oración en español' : 'Escribe una oración en Kaisu'; t.lang = d === 'es' ? 'es' : 'art-x-kaisu'; t.spellcheck = d === 'es'; };
const clear = () => { turn++; t.value = ''; res.innerHTML = '<p class="empty">Aquí aparece la traducción.</p>'; det.innerHTML = ''; history.replaceState(null, '', location.pathname); };
const CLASS = {T: 'cosa', E: 'evento', Q: 'cualidad', P: 'enlace', K: 'cantidad', N: 'número', A: 'adverbio', D: 'circunstancia', I: 'interjección', C: 'conjunción', M: 'marca', O: 'formador', W: 'pregunta', X: 'negación', G: 'persona y tiempo'}, GRAMMAR = {no: 'negación', q: 'pregunta', of: 'enlace', closer: 'cierre', name_mark: 'marca de nombre'};
let RULES = {}; const rules = () => Object.keys(RULES).length ? null : fetch(root + 'data/rules.json').then(r => r.json()).then(d => { RULES = d; }).catch(() => { /* the ids are shown */ });
const role = x => GRAMMAR[x.gloss] || (x.gloss[0] === '=' ? 'nombre' : CLASS[x.cls] || '');
const kaisuHTML = x => `<span class="k" lang="art-x-kaisu" data-say="${esc(x)}">${esc(x)}</span>`;
/* glosses written in backquotes or a word of Kaisu in bold inside the notes of the engine */
const rich = s => esc(s).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/`(.+?)`/g, '<code>$1</code>');
function result(r) {
  const K = r.from === 'es', S = r.sentences, good = S.filter(s => s.status !== 'none'), all = good.map(s => s.options[0].text).join(' ');
  const body = S.map((s, i) => s.status === 'none' ? `<p class="miss"><span class="sr">Sin traducir: </span>${esc(s.source)}</p>` : K ? `<p class="big">${kaisuHTML(s.options[0].text)}</p>` : `<p class="big">${esc(s.options[0].text)}</p>`).join('');
  const worst = S.some(s => s.status === 'none') ? 'none' : S.some(s => s.status === 'unchecked') ? 'unchecked' : 'checked', part = worst === 'none' && good.length; const [c, label, why] = STATE[worst];
  const badge = K || worst === 'none' ? `<p class="badge ${part ? 'warn' : c}">${part ? `Traducida en parte: ${good.length} de ${S.length} oraciones` : label}</p>${!part && why ? `<p class="why">${why}</p>` : ''}` : '<p class="badge ok">Leída con la gramática oficial</p>';
  const spoken = K ? all : S.map(s => s.source).join(' ');
  res.innerHTML = `${body}${good.length ? `<div class="acts">${`<button type="button" class="play" data-say="${esc(spoken)}" aria-label="Escuchar en Kaisu"></button>`}<button type="button" class="btn small copy">Copiar</button></div>` : ''}${badge}`;
  const cp = $('.copy', res); if (cp) cp.onclick = async () => { try { await navigator.clipboard.writeText(all); cp.textContent = 'Copiado'; } catch { const s = getSelection(), g = document.createRange(); g.selectNodeContents($('.big', res)); s.removeAllRanges(); s.addRange(g); cp.textContent = 'Seleccionado: usa Ctrl+C'; } setTimeout(() => { cp.textContent = 'Copiar'; }, 2200); };
  det.innerHTML = S.map((s, i) => one(s, K, S.length > 1)).join(''); arm(res); arm(det);
  det.onclick = e => { const b = e.target.closest('[data-alt]'); if (!b) return; const [i, j] = b.dataset.alt.split(',').map(Number), s = S[i]; s.options.unshift(...s.options.splice(j, 1)); s.status = s.options[0].status; result(r); res.scrollIntoView({block: 'nearest'}); };
  S.forEach((s, i) => det.querySelectorAll('.sent')[i].querySelectorAll('[data-j]').forEach(b => { b.dataset.alt = `${i},${b.dataset.j}`; }));
}
function one(s, K, many) {
  const title = many ? `<h2>${esc(s.source)}</h2>` : '<h2>Análisis</h2>';
  if (s.status === 'none') { const u = (s.unknown || []); return `<section class="sent">${title}<div class="state bad"><p>${rich(s.problem || 'No hay traducción.')}</p>${u.length ? `<p>${u.length === 1 ? 'Palabra desconocida' : 'Palabras desconocidas'}: ${u.map(w => `<a href="${root}diccionario/?q=${encodeURIComponent(w)}">${esc(w)}</a>`).join(', ')}. Prueba con un sinónimo, o <a href="https://github.com/jos-cab/kaisu/issues/new?template=2-mejora.yml&amp;title=${encodeURIComponent('Traductor: «' + u[0] + '»')}">avisa de que falta</a>.</p>` : ''}</div></section>`; }
  const o = s.options[0], k = K ? o.text : s.source, warn = (o.warnings || []), N = [...new Set([...(o.notes || []), ...(o.reading_notes || [])])].filter(x => !/formas de agrupar/.test(x));
  const table = (o.table || []).map(x => `<tr><td>${kaisuHTML(x.form)}</td><td>${esc(x.es)}${x.parts?.length > 1 ? `<br><small>${x.parts.map(p => `${esc(p[0])} «${esc(p[1])}»`).join(' + ')}</small>` : ''}</td><td>${esc(role(x))}</td></tr>`).join('');
  return `<section class="sent">${title}<div class="signline">${svg(k)}</div>${K && o.back ? `<p>Leída de vuelta: <b>${esc(o.back)}</b></p>` : ''}${warn.length ? `<ul class="warns">${warn.map(w => `<li><span class="badge warn">${w.code === 'name' ? 'Nombre' : w.code === 'ambiguous' ? 'Ambigüedad' : w.code === 'model' ? 'Modelo' : 'Diferencia'}</span> ${esc(w.text)}</li>`).join('')}</ul>` : ''}
<div class="cols"><div><h3>Palabra por palabra</h3><div class="table"><table><thead><tr><th scope="col">Kaisu</th><th scope="col">Significado</th><th scope="col">Papel</th></tr></thead><tbody>${table}</tbody></table></div></div>
<div>${(o.rules || []).length ? `<h3>Reglas usadas</h3><ul class="rules">${o.rules.map(x => `<li>${RULES[x] ? `<b>${esc(RULES[x][0])}.</b> ${rich(RULES[x][1])}` : esc(x)}</li>`).join('')}</ul>` : ''}${N.length ? `<h3>Para tener en cuenta</h3><ul>${N.map(x => `<li>${rich(x)}</li>`).join('')}</ul>` : ''}</div></div>
${s.options.length > 1 ? `<h3>Otras lecturas posibles</h3><ul class="alts">${s.options.slice(1).map((x, j) => `<li><button type="button" class="play s" data-say="${esc(x.text)}" aria-label="Escuchar"></button><span>${kaisuHTML(x.text)}<br>${esc(x.back || '')}</span><button type="button" class="btn small" data-j="${j + 1}">Usar esta</button></li>`).join('')}</ul>` : ''}</section>`;
}
async function run() {
  const text = t.value.trim(), d = f.dataset.dir; if (!text) { res.innerHTML = '<p class="empty">Escribe algo para traducir.</p>'; det.innerHTML = ''; t.focus(); return; }
  const me = ++turn, w = setTimeout(() => { if (me === turn) res.innerHTML = '<p class="wait">Traduciendo</p>'; }, 120);
  try { const [r] = await Promise.all([translate(text, {from: d}), loadSigns(root).catch(() => null), rules()]); if (me !== turn) return; if (!r.sentences.length) { res.innerHTML = '<p class="empty">No encuentro ninguna oración.</p>'; det.innerHTML = ''; } else result(r); history.replaceState(null, '', `?${d === 'es' ? 'es' : 'k'}=${encodeURIComponent(text)}`); }
  catch (e) { if (me !== turn) return; det.innerHTML = ''; res.innerHTML = `<div class="state bad"><p><b>${e.code === 'time' ? 'La oración es demasiado larga.' : e.code === 'load' || /data|fetch/i.test(e.message) ? 'No se pudo cargar el traductor.' : 'Algo falló al traducir.'}</b></p><p>${e.code === 'time' ? 'Divídela en oraciones más cortas.' : e.code === 'load' || /data|fetch/i.test(e.message) ? 'Comprueba la conexión y vuelve a intentarlo.' : 'Prueba con otra forma de decirlo.'}</p></div>`; }
  finally { clearTimeout(w); }
}
f.addEventListener('submit', e => { e.preventDefault(); run(); }); t.addEventListener('keydown', e => { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); run(); } }); t.addEventListener('focus', warm, {once: true});
$('.clear').onclick = () => { clear(); t.focus(); }; $('.swap').onclick = () => { const a = [...res.querySelectorAll('.big')].map(x => x.textContent).join(' '); dir(f.dataset.dir === 'es' ? 'kaisu' : 'es'); if (a) { t.value = a; run(); } else clear(); };
$('.try').addEventListener('click', e => { const b = e.target.closest('[data-text]'); if (!b) return; dir(b.dataset.from); t.value = b.dataset.text; run(); });
const u = new URLSearchParams(location.search); dir('es'); if (u.get('es')) { t.value = u.get('es'); run(); } else if (u.get('k')) { dir('kaisu'); t.value = u.get('k'); run(); }
