/* Spanish morphology for the translator: conjugation, number, gender, and the index from Spanish word forms to Kaisu words. */
(function (root) {
'use strict';
const flat = s => s.normalize('NFD').replace(/\u0301/g, '').normalize('NFC');
const ACC = {a: 'á', e: 'é', i: 'í', o: 'ó', u: 'ú'};
/* irregular verbs: ch stem change; yo first person; pt preterite stem; fu future stem; im short imperative; ge gerund; pa participle; ac accent on the last stem vowel */
const IRR = {};
const add = (s, o) => s.split(' ').forEach(v => IRR[v] = Object.assign(IRR[v] || {}, o));
Object.setPrototypeOf(IRR, null);
add('pensar empezar comenzar cerrar despertar calentar sentar entender perder defender encender atravesar negar regar temblar confesar recomendar apretar nevar extender atender gobernar merendar acertar', {ch: 'ie'});
add('contar encontrar probar mostrar demostrar recordar volar costar soñar acostar colgar almorzar mover doler morder llover resolver aprobar acordar sonar rodar soler tostar apostar', {ch: 'ue'}); add('volver devolver', {ch: 'ue', pa: 'vuelto'}); add('resolver', {pa: 'resuelto'});
add('sentir mentir advertir divertir preferir herir sugerir convertir hervir arrepentir referir invertir digerir', {ch: 'ie', e2: 'i'}); add('dormir', {ch: 'ue', e2: 'u'}); add('morir', {ch: 'ue', e2: 'u', pa: 'muerto'});
add('pedir seguir repetir servir medir elegir corregir vestir despedir conseguir perseguir impedir', {ch: 'i', e2: 'i'}); add('jugar', {ch: 'ue'}); add('oler', {ch: 'hue'}); add('reír sonreír', {re: 1});
add('avergonzar', {ch: 'üe'}); add('conocer agradecer ofrecer parecer merecer nacer crecer aparecer desaparecer reconocer pertenecer obedecer traducir', {zc: 1}); add('conducir producir traducir reducir', {zc: 1, pt: 'duj'});
add('tener', {ch: 'ie', yo: 'tengo', pt: 'tuv', fu: 'tendr', im: 'ten'}); add('obtener', {ch: 'ie', yo: 'obtengo', pt: 'obtuv', fu: 'obtendr', im: 'obtén'}); add('contener', {ch: 'ie', yo: 'contengo', pt: 'contuv', fu: 'contendr', im: 'contén'}); add('sostener', {ch: 'ie', yo: 'sostengo', pt: 'sostuv', fu: 'sostendr', im: 'sostén'}); add('detener', {ch: 'ie', yo: 'detengo', pt: 'detuv', fu: 'detendr', im: 'detén'}); add('mantener', {ch: 'ie', yo: 'mantengo', pt: 'mantuv', fu: 'mantendr', im: 'mantén'});
add('venir', {ch: 'ie', yo: 'vengo', pt: 'vin', fu: 'vendr', im: 'ven', ge: 'viniendo'}); add('poder', {ch: 'ue', pt: 'pud', fu: 'podr', ge: 'pudiendo'}); add('querer', {ch: 'ie', pt: 'quis', fu: 'querr'}); add('saber', {yo: 'sé', pt: 'sup', fu: 'sabr', su: 'sep'}); add('caber', {yo: 'quepo', pt: 'cup', fu: 'cabr'});
add('hacer', {yo: 'hago', pt: 'hic', fu: 'har', im: 'haz', pa: 'hecho'}); add('decir', {ch: 'i', yo: 'digo', pt: 'dij', fu: 'dir', im: 'di', ge: 'diciendo', pa: 'dicho'}); add('poner', {yo: 'pongo', pt: 'pus', fu: 'pondr', im: 'pon', pa: 'puesto'}); add('suponer', {yo: 'supongo', pt: 'supus', fu: 'supondr', im: 'supón', pa: 'supuesto'});
add('salir', {yo: 'salgo', fu: 'saldr', im: 'sal'}); add('valer', {yo: 'valgo', fu: 'valdr'}); add('traer', {yo: 'traigo', pt: 'traj'}); add('caer', {yo: 'caigo'}); add('romper', {pa: 'roto'}); add('escribir', {pa: 'escrito'}); add('abrir', {pa: 'abierto'}); add('cubrir', {pa: 'cubierto'}); add('descubrir', {pa: 'descubierto'}); add('imprimir', {pa: 'impreso'}); add('andar', {pt: 'anduv'}); add('ver', {yo: 'veo', pa: 'visto'});
add('enviar confiar esquiar guiar criar variar enfriar', {ac: 1}); add('continuar actuar reunir prohibir evaluar', {ac: 1});
const FULL = {
  ser: {pr: 'soy eres es somos sois son', ps: 'fui fuiste fue fuimos fuisteis fueron', ip: 'era eras era éramos erais eran', su: 'sea seas sea seamos seáis sean', im: 'sé', vos: 'sos', ge: 'siendo', pa: 'sido'},
  ir: {pr: 'voy vas va vamos vais van', ps: 'fui fuiste fue fuimos fuisteis fueron', ip: 'iba ibas iba íbamos ibais iban', su: 'vaya vayas vaya vayamos vayáis vayan', im: 've', vos: 'vas', ge: 'yendo', pa: 'ido'},
  estar: {pr: 'estoy estás está estamos estáis están', ps: 'estuve estuviste estuvo estuvimos estuvisteis estuvieron', su: 'esté estés esté estemos estéis estén', im: 'está', vos: 'estás', ge: 'estando', pa: 'estado'},
  haber: {pr: 'he has ha hemos habéis han', ps: 'hube hubiste hubo hubimos hubisteis hubieron', su: 'haya hayas haya hayamos hayáis hayan', fu: 'habr', vos: 'has', ge: 'habiendo', pa: 'habido'},
  dar: {pr: 'doy das da damos dais dan', ps: 'di diste dio dimos disteis dieron', su: 'dé des dé demos deis den', im: 'da', vos: 'das', ge: 'dando', pa: 'dado'},
  ver: {pr: 'veo ves ve vemos veis ven', ps: 'vi viste vio vimos visteis vieron', im: 've', vos: 'ves', ge: 'viendo', pa: 'visto'},
  oír: {pr: 'oigo oyes oye oímos oís oyen', ps: 'oí oíste oyó oímos oísteis oyeron', su: 'oiga oigas oiga oigamos oigáis oigan', im: 'oye', vos: 'oís', ge: 'oyendo', pa: 'oído'}};
const lastV = (s, f) => { const m = s.match(/^(.*)([aeiouü])([gq]u)$/) || s.match(/^(.*)([aeiouü])([^aeiou]*)$/); return m ? m[1] + f(m[2]) + m[3] : s; };
function spell(s, t, e) {                         // keep the sound of the stem before the ending
  const f = flat(e[0] || ''); if (t === 'ar' && f === 'e') return (s.endsWith('gu') ? s.slice(0, -1) + 'ü' : s.endsWith('c') ? s.slice(0, -1) + 'qu' : s.endsWith('g') ? s + 'u' : s.endsWith('z') ? s.slice(0, -1) + 'c' : s) + e;
  if (t !== 'ar' && 'ao'.includes(f)) return (s.endsWith('gu') ? s.slice(0, -1) : s.endsWith('g') ? s.slice(0, -1) + 'j' : /[^s]c$/.test(s) ? s.slice(0, -1) + 'z' : s.endsWith('qu') ? s.slice(0, -2) + 'c' : s) + e; return s + e;
}
const memo = {};
function conj(inf) {
  if (memo[inf]) return memo[inf]; const v = inf.replace(/se$/, ''), t = flat(v.slice(-2)), st = v.slice(0, -2), I = IRR[v] || {}, W = s => s.split(' '), o = {}; const F = FULL[v] || {};
  const change = s => I.ch === 'hue' ? 'huel' : I.ch ? lastV(s, x => ({ie: 'ie', ue: 'ue', i: 'i', 'üe': 'üe'})[I.ch]) : I.ac ? lastV(s, x => ACC[x] || x) : s, soft = s => I.e2 ? lastV(s, () => I.e2) : s;
  const uir = /[^gq]uir$/.test(v), vow = /[aeo]$/.test(st) && t !== 'ar', E = {ar: W('o as a amos áis an'), er: W('o es e emos éis en'), ir: W('o es e imos ís en')}[t];
  if (I.re) { const b = st.slice(0, -1); Object.assign(F, {pr: `${b}ío ${b}íes ${b}íe ${b}eímos ${b}eís ${b}íen`, ps: `${b}eí ${b}eíste ${b}ió ${b}eímos ${b}eísteis ${b}ieron`, su: `${b}ía ${b}ías ${b}ía ${b}iamos ${b}iáis ${b}ían`, im: b + 'íe', vos: b + 'eís', ge: b + 'iendo', pa: b + 'eído'}); }
  o.pr = F.pr ? W(F.pr) : E.map((e, k) => { if (k === 0) { if (I.yo) return I.yo; if (I.zc) return st.slice(0, -1) + 'zco'; } const s = k === 3 || k === 4 ? st : change(st); return uir && ![3, 4].includes(k) ? st + 'y' + e : spell(s, t, e); });
  const pe = t === 'ar' ? W('é aste ó amos asteis aron') : W('í iste ió imos isteis ieron');
  o.ps = F.ps ? W(F.ps) : I.pt ? W('e iste o imos isteis ieron').map((e, k) => I.pt === 'hic' && k === 2 ? 'hizo' : (I.pt === 'duj' ? v.slice(0, -5) + 'duj' : I.pt) + (/j$/.test(I.pt) && k === 5 ? 'eron' : e)) : v === 'ver' ? W('vi viste vio vimos visteis vieron') : pe.map((e, k) => (uir || vow) && (k === 2 || k === 5) ? st + (k === 2 ? 'yó' : 'yeron') : vow && [1, 3, 4].includes(k) ? st + 'í' + e.slice(1) : k === 2 || k === 5 ? spell(soft(st), t, e) : spell(st, t, e));
  o.ip = F.ip ? W(F.ip) : (t === 'ar' ? W('aba abas aba ábamos abais aban') : W('ía ías ía íamos íais ían')).map(e => (v === 'ver' ? 've' : st) + e);
  const fs = F.fu || I.fu || flat(v); o.fu = W('é ás á emos éis án').map(e => fs + e); o.co = W('ía ías ía íamos íais ían').map(e => fs + e);
  const ys = I.su || (o.pr[0] || '').replace(/o$/, ''), se = t === 'ar' ? W('e es e emos éis en') : W('a as a amos áis an');
  o.su = F.su ? W(F.su) : se.map((e, k) => { if ([3, 4].includes(k) && (I.ch || I.ac) && !I.yo && !I.su) return spell(t === 'ir' ? soft(st) : st, t, e); return t === 'ar' ? spell(k === 3 || k === 4 ? st : change(st), t, e) : ys + e; });
  const b3 = o.ps[5].replace(/ron$/, ''); o.is = ['ra', 'ras', 'ra', null, 'rais', 'ran'].map((e, k) => e ? b3 + e : b3.slice(0, -1) + ACC[b3.slice(-1)] + 'ramos'); o.i2 = ['se', 'ses', 'se', null, 'seis', 'sen'].map((e, k) => e ? b3 + e : b3.slice(0, -1) + ACC[b3.slice(-1)] + 'semos');
  o.vp = F.vos || st + {ar: 'ás', er: 'és', ir: 'ís'}[t]; o.ge = F.ge || I.ge || (t === 'ar' ? st + 'ando' : uir || vow ? st + 'yendo' : soft(st) + 'iendo'); o.pa = F.pa || I.pa || st + (t === 'ar' ? 'ado' : vow ? 'ído' : 'ido');
  o.tu = F.im || I.im || o.pr[2]; o.vi = st + ACC[t[0]]; if (v === 'ir') o.vi = 'andá'; o.inf = v; return memo[inf] = o;
}
/* nouns and adjectives */
const plural = w => { if (/\s/.test(w)) { const p = w.split(' '); p[0] = plural(p[0]); return p.join(' '); } if (/[aeioué]$/.test(w)) return w + 's'; if (/[áíóú]$/.test(w)) return w + 's'; const X = {país: 'países', imagen: 'imágenes', joven: 'jóvenes', examen: 'exámenes', orden: 'órdenes', origen: 'orígenes', carácter: 'caracteres', raíz: 'raíces', maíz: 'maíces', crimen: 'crímenes'}; if (Object.hasOwn(X, w)) return X[w]; if (/z$/.test(w)) return w.slice(0, -1) + 'ces'; if (/[^áéíóú]s$/.test(w) && !/^(mes|dios|gas|interés)$/.test(w)) return w; if (/[áéíóú][ns]$/.test(w)) return flat(w) + 'es'; return w + 'es'; };
const feminine = w => /o$/.test(w) ? w.slice(0, -1) + 'a' : /(or|és|ín|án|ón)$/.test(w) ? flat(w) + 'a' : w;
const FEM = new Set('mujer superficie serie especie mano foto red luz voz nariz flor carne sal nieve nube llave clave noche tarde sangre piel leche serpiente calle pared gente suerte parte clase mente raíz ley señal imagen cárcel sed hambre fe miel base fase torre fuente corriente frente orden opción piscina policía comunidad gallina persona víctima estación fiebre cruz paz vez capital pérdida nación región razón canción habitación reunión profesión'.split(' ')), MASC = new Set('pez juez día problema idioma sistema clima mapa planeta tema programa poema guardia sofá idiota artista fantasma dilema drama pijama príncipe insecto corazón camión avión autobús guión'.split(' '));
const gender = w => { const h = w.split(' ')[0]; return MASC.has(h) ? 'm' : FEM.has(h) || /(a|ción|sión|dad|tad|tud|umbre|ez|triz)$/.test(h) ? 'f' : 'm'; };
root.KaisuSpanish = {conj, plural, feminine, gender, flat, FULL}; if (typeof module !== 'undefined' && module.exports) module.exports = root.KaisuSpanish;
})(typeof self !== 'undefined' ? self : globalThis);
