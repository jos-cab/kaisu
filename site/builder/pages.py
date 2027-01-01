"""Every page that is not a lesson. Each function gives (address, html). Figures come from the repository when the site is built, never typed here."""
import csv, html, json, os, re, subprocess
from . import docs, layout, learn, markdown as MD, signs
from .layout import page, title, REPO
from kaisu import phonology as P, text
from kaisu.lexicon import roots, compounds
D, RA = docs.D, docs.RA; e = lambda s: html.escape(str(s), quote=True); k = docs.kaisu; W = text.write
ipa = lambda g: f'<span class="ipa">/{html.escape(text.pronounce(g))}/</span>'
say = lambda t, label=None, cls='play s': f'<button class="{cls}" type="button" data-say="{e(t)}" aria-label="Escuchar: {e(label or t)}"></button>'
es = lambda x, d=1: f'{x:.{d}f}'.replace('.', ',').replace('-', '−')
mil = lambda n: f'{n:,}'.replace(',', '.')
LANGS = dict(kaisu='Kaisu', en='Inglés', es='Español', zh='Chino mandarín', tr='Turco', vi='Vietnamita', eo='Esperanto')

# ---------- pieces that several pages use
WHO = dict(M=('yo', 'mí'), T=('tú', 'ti'), L=('él, ella', 'él, ella'), D=('nosotros', 'nosotros'), G=('ellos', 'ellos')); WHEN = dict(I='ahora', A='antes', U='después', E='si pudiera')
def two_inks(s): c = re.match('[^aeiou]+', s)[0]; return f'<span class="k ink"><i class="c">{c}</i><i class="v">{s[len(c):]}</i></span>'
def grid():
    """person and tense: the consonant says who, the vowel says when"""
    H = [('I', 'ahora'), ('A', 'pasado'), ('U', 'futuro'), ('E', 'condicional'), ('O', 'no sujeto')]; R = [('M', 'yo'), ('T', 'tú, ustedes'), ('L', 'él, ella, eso'), ('D', 'nosotros'), ('G', 'ellos; la gente'), ('C', 'que')]; o = '<div class="table grid-pt" tabindex="0" role="group" aria-label="Persona y tiempo"><table><thead><tr><td></td>'
    o += ''.join(f'<th scope="col">{b}<span class="k"><i class="v">-{a.lower()}</i></span></th>' for a, b in H) + '</tr></thead><tbody>'
    for a, b in R: o += f'<tr><th scope="row">{b}<span class="k"><i class="c">{a.lower()}-</i></span></th>' + ''.join(f'<td><button type="button" data-say="{W(a + x)}" aria-label="Escuchar {W(a + x)}: {b}, {y}">{signs.svg(W(a + x))}{two_inks(W(a + x))}</button></td>' for x, y in H) + '</tr>'
    return o + '</tbody></table></div>'
def sign_cell(s, label, sound, ink, lang): return f'<li><button type="button" data-say="{s}" aria-label="{label} /{sound}/. {"Escuchar la sílaba" if lang == "es" else "Listen to the syllable"} {s}">{signs.component(label)}<span class="k"><i class="{ink}">{label}</i></span><span class="ipa">/{sound}/</span></button></li>'
IPA = {**{x: x for x in 'ptkbdgmnljwhsieaou'}, 'c': 't͡ʃ', 'ai': 'ai̯', 'au': 'au̯', 'oi': 'oi̯'}
def letters(lang='es', h='h3'):
    C = ''.join(sign_cell(c + 'a', c, IPA[c], 'c', lang) for c in P.INITIALS) + sign_cell('kasa', 's', 's', 'c', lang); V = ''.join(sign_cell('m' + v, v, IPA[v], 'v', lang) for v in P.VOWELS + P.DIPHTHONGS)
    A, B = ('Consonantes, arriba', 'Vocales, abajo') if lang == 'es' else ('Consonants, above', 'Vowels, below')
    return f'<div class="inventory"><{h} class="h3">{A}</{h}><ul class="cells">{C}</ul><{h} class="h3">{B}</{h}><ul class="cells">{V}</ul></div>'
def anatomy():
    def part(t, c): return f'<figure>{signs.svg(t)}<figcaption>{k(t)} {c}</figcaption></figure>'
    return '<div class="anatomy">' + part('ka', '<b class="c">k</b> arriba, <b class="v">a</b> abajo') + part('gjal', 'la <b class="c">j</b> se añade arriba; la <b class="c">l</b> final, abajo') + part('nolsel', 'dos sílabas; el rombo de la <b class="c">s</b> dice que es una sola palabra') + part('Kaisu', 'una barra alta: es un <b>nombre</b>') + '</div>'
def sentences(): return '<ul class="examples">' + ''.join(docs.example(g, t, D.word_by_word(g, 'es')) for g, t in (('MI want water .', 'Quiero agua.'), ('where TI go ?', '¿Adónde vas?'), ('name MO LI name_mark =Ana .', 'Me llamo Ana.'), ('house big MO', 'Mi casa grande.'))) + '</ul>'
LAB = {
 'syllable': '<section class="lab" data-lab="syllable"><h3 class="labt">Laboratorio de sílabas</h3><p>Elige las piezas. Se apagan las que no pueden combinarse.</p><div class="lab-in"></div></section>',
 'signs': '<section class="lab" data-lab="signs"><h3 class="labt">De letras a signos</h3><label for="lab-signs">Texto en Kaisu</label><input id="lab-signs" type="text" value="mi wal man." autocomplete="off" autocapitalize="off" spellcheck="false"><div class="paperline" aria-live="polite"></div><div class="acts"><button type="button" class="btn small" data-act="say">Escuchar</button><button type="button" class="btn small" data-act="write">Ver el orden de los trazos</button><button type="button" class="btn small" data-act="svg">Guardar como imagen</button></div></section>',
 'say': '<section class="lab" data-lab="say"><label for="lab-say">Texto en Kaisu</label><textarea id="lab-say" rows="2" autocomplete="off" autocapitalize="off" spellcheck="false">jal! can mo li sel Hana.</textarea><div class="acts"><button type="button" class="btn main" data-act="say">Escuchar</button></div><div class="out" aria-live="polite"></div></section>',
}
NOJS = '<noscript><p class="state warn">Esta herramienta necesita JavaScript.</p></noscript>'
def parts(s, extra=()):
    """%%name%% in a text of the site -> its piece"""
    T = dict(anatomy=anatomy, letters=letters, sentences=sentences, grid=grid, **{'lab-' + a: (lambda b=b: b + NOJS) for a, b in LAB.items()}, **dict(extra)); return re.sub(r'%%([\w-]+)%%', lambda m: T[m[1]](), s)
def links(here, where=None):
    """link function of the documents, for a page at `here`"""
    up = '../' * here.count('/')
    def f(h, label, img):
        if img: return f'<img src="{up}img/{os.path.basename(h)}" alt="{e(label)}" loading="lazy">'
        if h.startswith('#') and where is not None:
            a = h[1:]; p = where.get(a); return (f'<a href="{up}{p[0]}{"#" + p[1] if p[1] else ""}">' if p and p[0] != here else f'<a href="{h}">'), '</a>'
        if h.startswith('../../') and os.path.exists(os.path.join(docs.RA, h[6:].split('#')[0])): h = f'{REPO}/blob/main/{h[6:]}'          # a file of the repository; the rest are pages of the site
        return f'<a href="{h}"{" rel=external" if h.startswith("http") and "jos-cab.github.io" not in h else ""}>', '</a>'
    return f
# official documents that are pages of the site; the others are in /referencia/
HOME = dict(manual='aprender/', full='diccionario/lista/', contributing='contribuir/')
def url(key, anchor='', here='', lang='es'):
    up = '../' * here.count('/'); a = '#' + anchor if anchor else ''
    if lang == 'en': return f'{up}en/{"" if key == "overview" else D.PAGES[key][1] + "/"}{a}'
    return f'{up}{HOME.get(key) or "referencia/" + D.PAGES[key][3] + "/"}{a}'
def charts(h, lang='es'):
    """the two drawings of the documents become live pieces"""
    h = re.sub(r'<div class="table"[^>]*><table>\n?<thead>(?:(?!</table>).)*?(?:no sujeto|not subject)(?:(?!</table>).)*</table></div>', lambda m: grid() if 'ahora' in m[0] else m[0], h, flags=re.S)
    h = re.sub(r'<p><img src="[^"]*1-signs-(?:es|en)\.svg"[^>]*></p>|<p><img src="[^"]*1-signs-(?:es|en)\.png"[^>]*></p>', lambda m: letters(lang, 'h3' if '<h2' in h[:m.start()] else 'h2'), h); return re.sub(r'<p><img src="[^"]*2-sentences-(?:es|en)\.png"[^>]*></p>', lambda m: sentences(), h)
def content(name, here, extra=()):
    f = f'site/content/{name}.md'; s = docs.expand(open(f'{RA}/{f}', encoding='utf8').read(), 'es', f, lambda a, b: url(a, b, here)); ids = {}; h = MD.render(parts(s, extra), links(here), k, 0, ids); return h, ids
def toc(ids, lang='es', n=2): L = [(a, t) for a, (l, t) in ids.items() if l == n]; return f'<nav class="toc" aria-label="{"En esta página" if lang == "es" else "On this page"}"><p>{"En esta página" if lang == "es" else "On this page"}</p><ul>{"".join(f"<li><a href=#{a}>{MD.inline(t, None, lambda x, ok: html.escape(x))}</a></li>" for a, t in L)}</ul></nav>' if len(L) > 2 else ''
# what each official document is, for search engines: (Spanish, English)
ABOUT = dict(overview=('Kaisu, un idioma construido, en una página: sonidos, gramática, palabras, escritura y estado de las pruebas.', 'Kaisu, a constructed language, on one page: sounds, grammar, words, writing, and how far it has been tested.'),
    manual=('Manual para aprender Kaisu desde cero, con cada ejemplo comprobado contra la gramática y el diccionario oficiales.', 'Learn Kaisu from zero to a short conversation. Every example is checked against the official grammar and dictionary.'),
    phonology=('La norma de los sonidos de Kaisu: letras, sílabas, división en palabras, acento y variantes que se admiten.', 'The sound rules of Kaisu: letters, syllables, how words are told apart, stress, and accepted variants.'),
    grammar=('La gramática oficial de Kaisu: orden, persona y tiempo, eventos, frases, preguntas, coma y comparaciones.', 'The official grammar of Kaisu: word order, person and tense, events, phrases, questions, the comma, and comparison.'),
    words=('Cómo se forman los compuestos, los nombres propios y los números en Kaisu.', 'How compounds, proper names, and numbers are formed in Kaisu.'),
    dictionary=('Cómo leer el diccionario de Kaisu: clases de palabras, marcos, relaciones y ejemplos.', 'How to read the Kaisu dictionary: word classes, frames, relations, and examples.'),
    full=('Todas las raíces de Kaisu en una sola tabla, con pronunciación, significado, ejemplo y relaciones.', 'Every root of Kaisu in one table, with its pronunciation, meaning, example, and relations.'),
    writing=('La norma de la escritura en columnas de Kaisu: cada letra, medidas, cifras, signos y notación.', 'The standard of the column script of Kaisu: every letter, its measures, digits, punctuation, and notation.'),
    decisions=('Las decisiones vigentes del diseño de Kaisu, con su número, su motivo y cuándo se tomaron.', 'The design decisions of Kaisu that are in force, with their numbers, reasons, and dates.'),
    validation=('Qué se comprobó de Kaisu, cómo repetirlo y qué falta por probar con personas.', 'What has been checked in Kaisu, how to repeat it, and what still has to be tested with people.'),
    human=('El plan y los materiales para probar Kaisu con personas. Todavía no se ha hecho ninguna prueba.', 'The plan and materials to test Kaisu with people. No such test has been done yet.'),
    sync=('Dónde vive cada contenido de Kaisu y cómo llega una decisión a la versión oficial.', 'Where each part of Kaisu lives, and how a decision reaches the official version.'),
    contributing=('Cómo corregir, proponer palabras o cambios de gramática, experimentar y programar para Kaisu, un idioma libre.', 'How to correct errors, propose words or grammar, run experiments, and write code for Kaisu, a free language.'),
    translator=('Cómo funciona el traductor de Kaisu, cuánto acierta y cómo se le puede añadir un motor de inteligencia artificial.', 'How the Kaisu translator works, how often it is right, and how an AI engine can be added to it.'),
    voice=('Cómo se hizo la voz sintética de Kaisu, qué tan fiel es, qué sonidos falla y cómo cambiarla por otra.', 'How the synthetic voice of Kaisu was made, how faithful it is, which sounds it misses, and how to replace it.'),
    website=('Cómo está hecho el sitio de Kaisu: partes, diseño, publicación y mantenimiento.', 'How the Kaisu website is made: parts, design, deployment, and maintenance.'))
def frame(h, side): return f'<div class="lesson-body{" with-toc" if side else ""}">{side}<article>{h}</article></div>'

# ---------- translations that the home page needs: made by the translator itself
def spanish(glosses):
    js = "const T=process.argv[1],K=require(T+'grammar.js'),B=require(T+'to-spanish.js'),D=require(T+'../data.json');K.load(D);B.init(D);const L=JSON.parse(require('fs').readFileSync(0));console.log(JSON.stringify(L.map(g=>B.fromGloss(g).map(x=>x.ok?x.es:'').join(' '))))"
    return json.loads(subprocess.run(['node', '-e', js, RA + '/tools/translator/src/'], input=json.dumps(glosses), capture_output=True, text=True, check=True).stdout)

def home():
    S = json.load(open(RA + '/benchmarks/results/summary.json')); tot = S['totals']['syllables']; G = {p + t: f'{p + t} want water .' for p in 'MTLDG' for t in 'IAUE'}; tr = dict(zip(G, spanish(list(G.values())))); assert all(tr.values())
    data = json.dumps({W(a): tr[a] for a in G}, ensure_ascii=False); mx = max(tot[x] for x in ('kaisu', 'en', 'es')); who = dict(M='yo', T='tú', L='él, ella', D='nosotros', G='ellos'); when = dict(I='ahora', A='antes', U='después', E='en condicional')
    radio = lambda n, L, ink, on: ''.join(f'<label><input type="radio" name="{n}" value="{a.lower()}"{" checked" if a == on else ""}><span><b class="k {ink}">{a.lower()}</b> {b}</span></label>' for a, b in L.items())
    bars = ''.join(f'<li class="{"us" if x == "kaisu" else ""}"><span class="n1">{LANGS[x]}</span><span class="bar" style="--x:{tot[x] / mx:.4f}"></span><b>{mil(tot[x])}</b></li>' for x in ('kaisu', 'en', 'es'))
    ex = ''.join(docs.example(g, t, D.word_by_word(g, 'es')) for g, t in (('TI hear MO q ?', '¿Me oyes?'), ('where TI go ?', '¿Adónde vas?'), ('book CO MA read , LI good .', 'El libro que leí es bueno.'), ('if LI rain , DI stay at house .', 'Si llueve, nos quedamos en casa.'), ('DO go !', '¡Vamos!')) if D.need(g, 'home'))
    ways = ''.join(f'<li><a href="{a}">{signs.svg(w)}<span><b>{l}</b><span>{d}</span></span></a></li>' for a, w, l, d in layout.NAV[1:])
    body = f'''<section class="hero">
<button class="wordmark" type="button" data-say="Kaisu" aria-label="Escuchar el nombre: Kaisu">{signs.svg('Kaisu', 'signs big')}</button>
<div><h1>Kaisu</h1>
<p class="said">{ipa('clear')} <span>«KAI-su»: claro, obvio</span></p>
<p class="lead">Un idioma construido, pensado para ser corto al hablar y regular en todo. Las palabras nunca cambian, cada letra suena siempre igual y no hacen falta pausas para saber dónde termina cada palabra.</p>
<div class="acts"><a class="btn main next" href="aprender/">Empezar a aprender</a><a class="btn" href="traductor/">Traducir una frase</a></div></div>
</section>

<section class="inks" aria-labelledby="dos-tintas">
<h2 id="dos-tintas">Una sílaba dice quién y cuándo</h2>
<p>Es toda la conjugación de Kaisu. La <b class="c">consonante</b> es la persona y la <b class="v">vocal</b>, el tiempo. Cámbialas y mira la frase.</p>
<form class="mixer" data-mix><fieldset><legend>¿Quién?</legend>{radio('p', who, 'c', 'M')}</fieldset><fieldset><legend>¿Cuándo?</legend>{radio('t', when, 'v', 'I')}</fieldset>
<output class="mixed"><span class="sg">{signs.svg('mi wal man.')}</span><span class="tx"><button class="play" type="button" data-say="mi wal man." aria-label="Escuchar la frase"></button><span><span class="kk"><span class="first">{two_inks('mi')}</span> <span class="k">wal man.</span></span><span class="tr">{e(tr['MI'])}</span></span></span></output><script type="application/json">{data}</script></form>
</section>

<section><h2 id="asi-suena">Así suena</h2>
<p>Toca una frase. Abajo verás cada palabra, con sus signos, sus sílabas y su significado.</p>
<ul class="examples">{ex}</ul>
</section>

<section class="ideas"><h2 id="que-busca">Qué busca</h2>
<dl><div><dt>Corto</dt><dd>Las 340 raíces más usadas tienen una sola sílaba. Las otras 283 tienen dos.</dd></div>
<div><dt>Regular</dt><dd>Sin conjugación, género ni excepciones. Lo que describe va siempre detrás: {k(W('house big MO'))} es «mi casa grande».</dd></div>
<div><dt>Claro</dt><dd>Cada oración tiene una sola lectura oficial. Y toda sílaba que no empieza por <i>s</i> abre una palabra nueva: <span class="k">miwalman</span> solo puede ser {k('mi wal man')}.</dd></div></dl>
</section>

<section class="evidence"><h2 id="que-se-sabe">Qué se sabe y qué no</h2>
<div class="two"><div><p>Los mismos 218 mensajes, en sílabas:</p><ul class="minibars">{bars}</ul><p><a href="benchmarks/">La comparación completa, con seis lenguas y sus límites</a></p></div>
<div><p><b>Eso no demuestra que sea más rápido, más claro ni mejor.</b> Menos sílabas no es menos tiempo. El idioma lo diseñó, lo tradujo y lo midió una inteligencia artificial, y <b>ninguna persona lo ha aprendido todavía</b>.</p><p>Si quieres ser de las primeras, <a href="contribuir/#hacer-un-experimento">eso es lo que más falta hace</a>.</p></div></div>
</section>

<section><h2 id="por-donde-seguir">Por dónde seguir</h2><ul class="ways">{ways}</ul>
<p>Kaisu es libre. El código, los datos y la historia están en <a href="{REPO}">GitHub</a>.</p></section>'''
    yield '', page('', 'Kaisu, un idioma construido', 'Kaisu es un idioma construido, corto y regular. Curso en doce lecciones, diccionario con sonido, traductor y escritura propia. Libre y gratuito.', body, scripts=('js/home.js',), cls='p-home', alt='en/')

def dictionary():
    R, C = roots(), compounds(); o = sorted({r['field'] for r in R.values()}); F = FIELD; cl = D.CLASS['es']; used = {r['class'] for r in R.values()} | {r.get('class', 'T') for r in C.values()}
    body = title('mju', 'Diccionario', f'{len(R)} raíces y {len(C)} compuestos. Busca en español o en Kaisu.') + f'''
<form class="finder" role="search" onsubmit="return false"><div class="q"><label for="q">Palabra</label><input id="q" type="search" placeholder="agua, man, comer…" autocomplete="off" autocapitalize="off" spellcheck="false" enterkeyhint="search"></div>
<div><label for="fc">Clase</label><select id="fc"><option value="">Todas</option>{"".join(f'<option value="{a}">{cl[a].capitalize()}</option>' for a in sorted(used, key=lambda a: cl[a]))}</select></div>
<div><label for="ff">Tema</label><select id="ff"><option value="">Todos</option>{"".join(f'<option value="{a}">{F[a].capitalize()}</option>' for a in sorted(o, key=lambda a: F[a]))}</select></div>
<div><label for="fk">Tipo</label><select id="fk"><option value="">Raíces y compuestos</option><option value="r">Solo raíces</option><option value="c">Solo compuestos</option></select></div></form>
<p class="count" role="status"><span class="wait">Cargando el diccionario</span></p>
<div class="dict"><ul class="hits" aria-label="Resultados"></ul><article class="entry" aria-live="polite" tabindex="-1"></article></div>
<noscript><p class="state warn">El buscador necesita JavaScript. La <a href="lista/">lista completa</a> no.</p></noscript>
<p class="src">También hay una <a href="lista/">lista completa en una página</a> y el <a href="{REPO}/blob/main/dictionary/dictionary.json">archivo de datos</a>. ¿Falta una palabra? <a href="../contribuir/#proponer-una-palabra">Cómo proponerla</a>.</p>'''
    yield 'diccionario/', page('diccionario/', 'Diccionario', f'Diccionario de Kaisu con {len(R)} raíces y {len(C)} compuestos: significado, pronunciación con audio, ejemplos y relaciones.', body, scripts=('js/dictionary.js',), cls='p-dict')
    h = MD.render(docs.expand(re.sub(r'^# .*\n', '', D.full('es')), 'es', 'full', lambda a, b: url(a, b, 'diccionario/lista/')), links('diccionario/lista/'), k); h = re.sub(r'<td><strong>([a-z-]+)</strong></td>', lambda m: f'<td>{k(m[1])}</td>', h)
    yield 'diccionario/lista/', page('diccionario/lista/', 'Lista completa del diccionario', 'Todas las palabras oficiales de Kaisu en una sola página.', title('mju', 'Lista completa') + h, cls='p-list')
FIELD = dict(relation='relación', link='enlace', quantity='cantidad', pointer='señalar', number='números', person='personas', body='cuerpo', animal='animales', plant='plantas y comida', nature='naturaleza', time='tiempo', place='lugares', object='objetos', abstract='ideas', motion='movimiento', possession='tener y dar', perception='sentidos y mente', speech='hablar', will='querer', action='acciones', measure='medida', value='valor', circumstance='circunstancia')

def translator():
    ex = [('es', x) for x in ('Quiero que vengas mañana.', '¿Dónde está la estación de tren?', 'El perro de Ana es más grande que el gato.', 'No puedo dormir porque tengo hambre.')] + [('kaisu', W(g)) for g in ('book CO MA read , LI good .', 'if LI rain , DI stay at house .')]
    chips = ''.join(f'<button type="button" class="btn small" data-from="{a}" data-text="{e(b)}"{" lang=art-x-kaisu" if a != "es" else ""}>{e(b)}</button>' for a, b in ex)
    body = title('gwik-lansal', 'Traductor', 'Funciona con reglas, dentro de tu navegador. Cuando no entiende una oración, lo dice.') + f'''
<form class="tr" data-dir="es"><div class="dir"><span class="from" id="from-l">Español</span><button type="button" class="swap" aria-label="Cambiar el sentido de la traducción" title="Cambiar el sentido"></button><span class="to" id="to-l">Kaisu</span></div>
<div class="io"><div class="in"><label class="sr" for="text">Texto para traducir</label><textarea id="text" rows="4" maxlength="1200" placeholder="Escribe una oración en español" spellcheck="false"></textarea><div class="acts"><button type="submit" class="btn main">Traducir</button><button type="button" class="btn clear">Limpiar</button></div></div>
<div class="res" aria-live="polite" aria-labelledby="to-l"><p class="empty">Aquí aparece la traducción.</p></div></div></form>
<div class="try"><p>Prueba con:</p><div class="acts">{chips}</div></div>
<div class="detail"></div>{NOJS}
<section class="about"><h2 id="que-esperar">Qué esperar</h2>
<div class="table" tabindex="0" role="group" aria-label="Tabla"><table><thead><tr><th scope="col">Estado</th><th scope="col">Qué quiere decir</th></tr></thead><tbody>
<tr><td><span class="badge ok">Verificada</span></td><td>La gramática oficial la acepta y, leída de vuelta, dice lo mismo. La comprobó un programa, no una persona.</td></tr>
<tr><td><span class="badge warn">Sin verificar</span></td><td>Es gramatical, pero al leerla de vuelta no sale exactamente lo mismo. Revísala.</td></tr>
<tr><td><span class="badge none">No traducida</span></td><td>No conoce una palabra o una construcción. Prefiere callar a inventar.</td></tr></tbody></table></div>
<p>En una prueba con 250 oraciones que nunca había visto, <b>tradujo 4 de cada 10</b>. De las que tradujo, 8 de cada 10 eran correctas, según la inteligencia artificial que lo programó. Entiende mejor las oraciones cortas y directas.</p>
<p>De Kaisu a español traduce cualquier oración que cumpla la gramática.</p>
<p><a href="../referencia/traductor/">Cómo funciona por dentro</a>. Lo que escribes no sale de tu dispositivo.</p></section>'''
    yield 'traductor/', page('traductor/', 'Traductor', 'Traductor entre español y Kaisu con análisis gramatical, pronunciación y avisos. Gratis, privado y sin conexión.', body, scripts=('js/translate/view.js',), cls='p-tr')

def benchmarks():
    S = json.load(open(RA + '/benchmarks/results/summary.json')); L = ['kaisu', 'en', 'es', 'zh', 'tr', 'vi', 'eo']
    def chart(m, unit):
        M, A = S['means'][m], S['all'][m]; mx = max(M.values()); o = f'<div class="table" tabindex="0" role="group" aria-label="Tabla"><table class="chart"><caption class="sr">{unit} por mensaje, promedio</caption><thead><tr><th scope="col">Lengua</th><th scope="col" colspan="2">{unit} por mensaje</th><th scope="col">Kaisu frente a ella</th><th scope="col" class="n">Intervalo del 95 %</th></tr></thead><tbody>'
        for x in sorted(L, key=lambda x: M[x]):
            d = ''
            if x != 'kaisu': a = A[x]; lo, hi = a['ci']; s = f'{es(abs(a["diff"]) * 100)} % {"más corto" if a["diff"] < 0 else "más largo"}' if lo * hi > 0 else 'sin diferencia clara'; d = f'<td class="{"worse" if lo > 0 else ""}">{s}</td><td class="n">{"+" if lo > 0 else ""}{es(lo * 100)} a {"+" if hi > 0 else ""}{es(hi * 100)}</td>'
            else: d = '<td></td><td></td>'
            o += f'<tr class="{"us" if x == "kaisu" else ""}"><th scope="row">{LANGS[x]}</th><td class="b"><span class="bar" style="--x:{M[x] / mx:.4f}"></span></td><td class="n val">{es(M[x])}</td>{d}</tr>'
        return o + '</tbody></table></div>'
    cats = dict(greetings='Saludos', introductions='Presentarse', basic_needs='Necesidades', everyday_actions='Acciones diarias', descriptions='Descripciones', locations='Lugares', relationships='Relaciones', questions='Preguntas', negations='Negaciones', instructions='Instrucciones', time='Tiempo', cause='Causas', compound='Frases unidas', complex='Textos complejos')
    en = S['by_category']; order = sorted(cats, key=lambda c: en[c]['syllables']['en']['diff']); lim = .26
    def dots():
        o = '<div class="table" tabindex="0" role="group" aria-label="Tabla"><table class="chart dv"><caption class="sr">Diferencia de sílabas entre Kaisu e inglés en cada tema</caption><thead><tr><th scope="col">Tema</th><th scope="col"><span class="ax"><span>más corto</span><span>igual</span></span></th><th scope="col" class="n">Diferencia</th><th scope="col" class="n">Mensajes</th></tr></thead><tbody>'
        for c in order: d = en[c]['syllables']['en']['diff']; o += f'<tr><th scope="row">{cats[c]}</th><td class="b"><span class="dbar" style="--x:{abs(d) / lim:.4f}"></span></td><td class="n val">{es(d * 100)} %</td><td class="n">{S["categories"][c]}</td></tr>'
        return o + '</tbody></table></div>'
    a = S['all']['syllables']
    def split():
        o = '<div class="legend" aria-hidden="true"><span class="s1">Kaisu más corto</span><span class="s2">Igual</span><span class="s3">Kaisu más largo</span></div><div class="table" tabindex="0" role="group" aria-label="Tabla"><table class="chart sp"><thead><tr><th scope="col">Frente a</th><th scope="col"><span class="sr">Reparto</span></th><th scope="col" class="n">Más corto</th><th scope="col" class="n">Igual</th><th scope="col" class="n">Más largo</th></tr></thead><tbody>'
        for x in L[1:]: s, q = a[x]['shorter'], a[x]['equal']; r = 1 - s - q; o += f'<tr><th scope="row">{LANGS[x]}</th><td class="b"><span class="parts" aria-hidden="true"><i class="s1" style="flex:{s:.3f}"></i><i class="s2" style="flex:{q:.3f}"></i><i class="s3" style="flex:{r:.3f}"></i></span></td><td class="n">{round(s * 100)} %</td><td class="n">{round(q * 100)} %</td><td class="n">{round(r * 100)} %</td></tr>'
        return o + '</tbody></table></div>'
    LL = S['learning_load']; load = '<div class="table" tabindex="0" role="group" aria-label="Tabla"><table><thead><tr><th scope="col">En los mismos mensajes</th>' + ''.join(f'<th scope="col" class="n">{LANGS[x]}</th>' for x in L) + '</tr></thead><tbody>' + ''.join(f'<tr><th scope="row">{t}</th>' + ''.join(f'<td class="n">{mil(LL[x][f])}</td>' for x in L) + '</tr>' for f, t in (('different_words', 'Palabras distintas'), ('words_for_80_percent', 'Palabras que cubren el 80 %'), ('different_letters_or_characters', 'Letras o caracteres distintos'))) + '</tbody></table></div>'
    opts = ''.join(f'<option value="{c}">{t}</option>' for c, t in cats.items()); lo = ''.join(f'<option value="{x}"{" selected" if x == "es" else ""}>{LANGS[x]}</option>' for x in L[1:])
    body = title('hwisul', 'Benchmarks', f'{S["items"]} mensajes dichos en siete lenguas. Cuánto ocupa cada uno, cómo se midió y qué no demuestra.') + f'''
<div class="state warn"><p><b>Esto lo hizo y lo evaluó una inteligencia artificial, la misma que diseñó el idioma.</b> Los datos y los programas son públicos y cualquiera puede repetir las cuentas, pero <b>falta una validación humana independiente</b>.</p></div>
<div class="lesson-body"><article>
<h2 id="silabas">Sílabas</h2>
<p>Cuántos golpes de voz hacen falta para decir lo mismo. Es la medida que Kaisu quiso reducir, y donde más gana.</p>{chart('syllables', 'Sílabas')}
<p><b>Menos sílabas no es hablar más rápido.</b> Las lenguas con muchas sílabas suelen decirlas más deprisa. El tiempo real solo se conocerá cuando alguien hable Kaisu.</p>
<h2 id="sonidos">Sonidos</h2>
<p>Cuántas vocales y consonantes sueltas se pronuncian. Las sílabas de Kaisu están más cargadas que las del español, así que aquí la ventaja baja. <b>Frente al inglés no hay una diferencia clara.</b></p>{chart('phonemes', 'Sonidos')}
<h2 id="caracteres">Caracteres escritos</h2>
<p>Cuánto ocupa en letras, con espacios y signos. <b>El chino escrito es mucho más corto</b>, porque cada carácter vale por una sílaba entera. La escritura propia de Kaisu hace lo mismo, pero aquí se cuentan sus letras latinas.</p>{chart('chars', 'Caracteres')}
<h2 id="palabras">Palabras</h2>
<p>Depende mucho de dónde se pone el espacio: el turco une en una palabra lo que otras lenguas separan. Es la medida menos útil para comparar, y se da para no esconderla.</p>{chart('words', 'Palabras')}
<h2 id="mensaje-a-mensaje">Mensaje a mensaje</h2>
<p>Un promedio puede ocultar muchos casos en contra. Este es el reparto en sílabas, mensaje por mensaje. Frente al inglés, Kaisu es <b>más largo en {round((1 - a['en']['shorter'] - a['en']['equal']) * 100)} de cada 100</b>.</p>{split()}
<h2 id="por-tema">Por tema, frente al inglés</h2>
<p>Gana más donde el inglés necesita palabras auxiliares, como en las negaciones. Gana poco en preguntas, instrucciones y lugares. Hay solo de 13 a 16 mensajes por tema: son cifras orientativas.</p>{dots()}
<h2 id="cuanto-hay-que-aprender">Cuánto hay que aprender</h2>
<p>En Kaisu hacen falta menos palabras distintas para decir lo mismo, en parte porque las palabras no cambian de forma. No son horas de estudio: eso no se ha medido.</p>{load}
<h2 id="los-mensajes">Los mensajes</h2>
<p>Las seis lenguas naturales usan traducciones humanas publicadas. Kaisu lo tradujo la inteligencia artificial.</p>
<form class="finder b" onsubmit="return false"><div><label for="bc">Tema</label><select id="bc">{opts}</select></div><div><label for="bl">Comparar con</label><select id="bl">{lo}</select></div></form><div class="pairs" aria-live="polite"><p class="wait">Cargando los mensajes</p></div>
<h2 id="metodo">Cómo se hizo</h2>
<ol><li><b>El plan se escribió antes</b> de traducir y de medir, y no se cambió.</li>
<li><b>202 oraciones</b> al azar de <a href="https://tatoeba.org" rel="external">Tatoeba</a>, en catorce temas, que existieran en las seis lenguas, y <b>16 textos</b> de <a href="https://github.com/facebookresearch/flores" rel="external">FLORES-200</a>, traducidos por profesionales.</li>
<li><b>Se tradujeron a Kaisu</b> y la gramática oficial comprobó cada uno. No se retiró ningún mensaje en el que Kaisu perdiera.</li>
<li><b>Un programa contó</b> sílabas, sonidos, caracteres y palabras en cada lengua.</li>
<li><b>El intervalo del 95 %</b> se calculó repitiendo el sorteo de los mensajes 10.000 veces. Si incluye el cero, no hay una diferencia clara.</li></ol>
<h2 id="limites">Qué no demuestra</h2>
<ul><li>No demuestra que Kaisu sea más rápido, más fácil ni mejor.</li><li>Tradujo quien diseñó el idioma, conociendo la meta. En un prototipo anterior, dos traductores independientes ahorraron menos.</li><li>Las oraciones de Tatoeba son cortas y las escriben voluntarios. No son una conversación real.</li><li>Kaisu deja al contexto cosas que otras lenguas dicen siempre: «él» o «ella», singular o plural, «el» o «un». Parte del ahorro viene de ahí.</li></ul>
<p>El informe completo, en inglés: <a href="{REPO}/blob/main/benchmarks/REPORT.md">resultados</a>, <a href="{REPO}/blob/main/benchmarks/METHODOLOGY.md">método</a> y <a href="{REPO}/tree/main/benchmarks">datos y programas</a>.</p>
</article></div>'''
    yield 'benchmarks/', page('benchmarks/', 'Benchmarks', 'Kaisu comparado con inglés, español, chino, turco, vietnamita y esperanto en 218 mensajes: sílabas, sonidos y caracteres, con método y límites.', body, scripts=('js/bench.js',), cls='p-bench')

def writing():
    h, ids = content('escritura', 'escritura/'); yield 'escritura/', page('escritura/', 'Escritura', 'El alfabeto de Kaisu, sus signos propios en columnas, las reglas de ortografía y una fuente libre.', title('gwe', 'Escritura') + frame(h, toc(ids)), scripts=('js/labs.js',), cls='p-write')
def sounds():
    R = roots(); pick = {**{m[0]: m[1] for m in re.findall(r'^\| ([a-z]{1,2}) \| /[^/]+/ \| [^|]+ \| \{\{W: (\w+)\}\}', docs.source('manual', 'es')[0], re.M)}, **dict(a='water', e='house', i='number', o='eat', u='sleep')}; use = lambda f: next(r for r in sorted(roots().values(), key=lambda r: len(r['form'])) if f(r['form'])); how = dict(re.findall(r'^\| ([a-z]{1,2}) \| /[^/]+/ \| ([^|]+) \|', docs.source('manual', 'es')[0], re.M)); vow = dict(a='como en *casa*', e='como en *mesa*', i='como en *hilo*', o='como en *ola*', u='como en *luna*')
    def row(l, s, f): r = R[pick[l]] if l in pick and f(R[pick[l]]['form']) else use(f); return f'<li>{say(s)}<div class="lt">{signs.component(l)}<span class="k big"><i class="{"c" if l in "ptkbdgmnljwhcs" else "v"}">{l}</i></span><span class="ipa">/{IPA[l]}/</span></div><p>{MD.inline((how.get(l) or vow.get(l)).strip(), None, k)}</p><p>{k(r["form"])} <span class="ipa">{r["pronunciation"]}</span> {D.meaning(r["id"], "es")}</p></li>'
    cons = lambda: '<ul class="sounds">' + ''.join(row(c, c + 'a', lambda f, c=c: f[0] == c) for c in P.INITIALS) + row('s', 'kasa', lambda f: 's' in f) + '</ul>'; nuc = lambda s: P.parts(s)[2]
    vows = lambda: '<ul class="sounds">' + ''.join(row(v, 'm' + v, lambda f, v=v: len(P.syllabify(f)) == 1 and nuc(f) == v) for v in P.VOWELS + P.DIPHTHONGS) + '</ul>'
    def table():
        S = P.syllables(); o = ''
        for c in P.INITIALS: L = [s for s in S if s[0] == c]; o += f'<details><summary>{signs.component(c)}<span class="k">{c}-</span> <span>{len(L)} sílabas</span></summary><p class="syls">' + ' '.join(f'<button type="button" class="k" data-say="{s}" data-quiet>{s}</button>' for s in L) + '</p></details>'
        L = ['s' + r for r in P.rimes()]; return o + f'<details><summary>{signs.component("s")}<span class="k">-s-</span> <span>{len(L)}, solo dentro de palabra</span></summary><p class="syls">' + ' '.join(f'<button type="button" class="k" data-say="ka{s}" data-quiet>-{s}</button>' for s in L) + '</p></details>'
    off = lambda: '<div class="offline"><button type="button" class="btn" data-offline>Descargar todos los sonidos</button><p role="status"></p></div>'
    h, ids = content('pronunciacion', 'pronunciacion/', dict(consonants=cons, vowels=vows, table447=table, offline=off).items()); ids['sin-conexion'] = (2, 'Sin conexión')
    yield 'pronunciacion/', page('pronunciacion/', 'Pronunciación y audio', 'Oye cada letra, sílaba y palabra de Kaisu. Sonidos, alfabeto fonético y una voz que funciona en el navegador.', title('dain', 'Pronunciación y audio') + frame(h, toc(ids)), scripts=('js/labs.js',), cls='p-sound')
def about():
    h, ids = content('acerca', 'acerca/', dict(version=lambda: f'{layout.VERSION}, 1 de enero de 2027').items()); yield 'acerca/', page('acerca/', 'Acerca de Kaisu', 'Historia, ideas, estado, límites conocidos y licencias de Kaisu, un idioma construido y libre.', title('kaisu', 'Acerca de Kaisu') + frame(h, toc(ids)), cls='p-about')

def official():
    """the official documents, in both languages"""
    words = dict(overview='lansal', phonology='dain', grammar='lansal', words='mju', dictionary='mju', full='mju', writing='gwe', decisions='hwisul', validation='col', human='cau', sync='gain', contributing='mai', translator='gwik-lansal', voice='besen', website='gwik', manual='hain'); R = roots(); ok = {r['form'] for r in R.values()} | {'gwik-lansal'}; assert set(words.values()) <= ok, set(words.values()) - ok
    for l in ('es', 'en'):
        rows = ''
        for key, p in D.PAGES.items():
            t, slug = (p[2], p[3]) if l == 'es' else (p[0], p[1]); here = url(key, '', '', l)
            if l == 'es' and key in ('manual', 'full'): continue
            s, f = docs.source(key, l); s = re.sub(r'^# .*\n', '', s, count=1); ids = {}; h = charts(MD.render(docs.expand(s, l, f, lambda a, b: url(a, b, here, l)), links(here), k, 0, ids), l)
            if key == 'full': h = re.sub(r'<td><strong>([a-z-]+)</strong></td>', lambda m: f'<td>{k(m[1])}</td>', h)
            pair = url(key, '', '', 'en' if l == 'es' else 'es'); d = ABOUT[key][l == 'en']; src = f'docs/source/{l}/{slug}.md' if key != 'full' else 'dictionary/roots.csv'
            foot = f'<p class="src">{"Documento oficial" if l == "es" else "Official document"}: <a href="{REPO}/blob/main/{src}">{src}</a>.</p>'; yield here, page(here, t + (' (norma oficial)' if key == 'writing' and l == 'es' else ''), d, title(words[key], t) + frame(h + foot, toc(ids, l)), lang=l, cls='p-doc', alt=pair, scripts=())
            if l == 'es' and key != 'contributing': rows += f'<li><a href="../{here}">{signs.svg(words[key])}<span><b>{t}</b></span></a></li>'
        if l == 'es': yield 'referencia/', page('referencia/', 'Documentos oficiales', 'La norma de Kaisu: fonología, gramática, palabras, escritura, decisiones y validación.', title('lansal', 'Documentos oficiales', 'La norma completa. El curso enseña; estos documentos deciden.') + f'<ul class="ways">{rows}</ul><p><a href="../en/" hreflang="en" lang="en">All of these documents are also in English</a>.</p>', cls='p-ref')
def lessons():
    labs = {a: b + NOJS for a, b in LAB.items()}
    for a, h in learn.build(url, labs, links, charts):
        if isinstance(h, dict): body = title('hain', 'Aprender Kaisu', 'Doce lecciones, desde los sonidos hasta una conversación. Todo se puede escuchar.') + f'<p class="progress" role="status" hidden></p><ol class="ways course">{h["rows"]}</ol><section><h2 id="como-usarlo">Cómo usarlo</h2><p>Hazlas en orden. De la 2 a la 5 aprendes los sonidos y las letras; de la 6 a la 8, las palabras y la gramática; las demás son práctica. Los números de las lecciones están escritos con las cifras de Kaisu.</p><p>Toca cualquier palabra en Kaisu para oírla. Los ejercicios cambian cada vez, y tu progreso se guarda solo en este navegador.</p><p>El texto es el del <a href="{REPO}/blob/main/docs/es/manual.md">manual oficial</a>, y un programa comprobó cada ejemplo con el diccionario y la gramática.</p></section>'; h = page(a, 'Aprender', 'Curso gratuito de Kaisu en doce lecciones con audio y ejercicios: alfabeto, pronunciación, escritura, gramática y conversación.', body, scripts=('js/learn.js',), cls='p-course', alt='en/manual/')
        yield a, h
def missing(): yield '404.html', page('404.html', 'Página no encontrada', 'Esta dirección no existe.', title('joi', 'Esta página no existe', f'{k("joi")} quiere decir «no». Puede que la dirección haya cambiado. Si no tienes conexión, puede que aún no esté guardada en tu dispositivo.') + '<div class="acts"><a class="btn main" href="/kaisu/">Ir al inicio</a><a class="btn" href="/kaisu/diccionario/">Buscar una palabra</a></div>', root='/kaisu/', noindex=True)
ALL = (home, lessons, dictionary, translator, writing, sounds, benchmarks, about, official, missing)
