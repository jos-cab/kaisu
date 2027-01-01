"""The twelve lessons. Their text is the official manual (docs/source/es/manual.md), cut by headings: nothing is written twice. Every heading of the manual
must be used exactly once, so a new section of the manual cannot be forgotten. Exercises come from examples/, the dictionary and the manual itself."""
import html, json, random, re
from . import docs, markdown as MD, signs
from .layout import page, REPO
from kaisu import grammar as G, phonology as P, text
from kaisu.lexicon import roots, compounds
D = docs.D
# address, title, what you get, sections of the manual, laboratories and exercises that follow it
LESSONS = [
 ('introduccion', 'Introducción', 'Qué es Kaisu, en qué se diferencia del español y qué se puede esperar de él.', ['1. Qué es Kaisu', 'En qué se diferencia del español', 'Ventajas y límites'], ['mean1']),
 ('alfabeto', 'Alfabeto', 'Diecinueve letras. Cada una suena siempre igual.', ['2. Pronunciar', 'Las letras y sus sonidos'], ['letters']),
 ('pronunciacion', 'Pronunciación', 'Dónde va la fuerza, y las primeras frases en voz alta.', ['El acento', 'Practica en voz alta'], ['hear']),
 ('silabas', 'Formación de sílabas', 'El molde de todas las sílabas, y cómo se sabe dónde empieza cada palabra.', ['La sílaba', 'Las palabras y dónde terminan'], ['lab-syllable', 'syllables']),
 ('escritura', 'Escritura', 'Letras latinas, nombres, números y los signos propios.', ['3. Escribir', 'Con letras latinas', 'Los nombres propios', 'Los números', 'Con los signos propios'], ['lab-signs', 'signs']),
 ('palabras', 'Formación de palabras', 'Raíces, compuestos y descripciones.', ['4. Construir palabras', 'Raíces', 'Unir raíces', 'Describir con varias palabras'], ['compounds']),
 ('gramatica', 'Gramática', 'El orden, la tabla de persona y tiempo, y las piezas de una oración.', ['5. Gramática', 'La idea central', 'La tabla que tienes que aprender', 'Las cosas', 'Cuando el sujeto es una cosa', 'Ser y estar', 'Los eventos', 'No', 'Cuántos y cuáles', 'El momento y el desarrollo', 'Palabras de enlace'], ['person']),
 ('oraciones', 'Construcción de oraciones', 'Preguntar, pedir, describir con «que», unir frases y comparar.', ['Preguntar', 'Pedir y proponer', 'Describir con una oración: «que»', 'Unir frases, y el trabajo de la coma', 'Comparar'], ['order']),
 ('ejemplos', 'Ejemplos cotidianos', 'Seis niveles, de una palabra a una oración compleja.', ['6. Frases prácticas', 'Nivel 1. Palabras', 'Nivel 2. Expresiones sencillas', 'Nivel 3. Oraciones básicas', 'Nivel 4. Frases de cada día', 'Nivel 5. Preguntas y respuestas', 'Nivel 6. Oraciones complejas'], ['mean2']),
 ('conversaciones', 'Conversaciones', 'Diálogos breves, para escuchar enteros o frase por frase.', ['Nivel 7. Conversaciones breves'], ['hear2']),
 ('errores', 'Errores frecuentes', 'Lo que suele salir mal, por qué, y cómo se dice.', ['7. Errores comunes', 'Lo que el español te hará olvidar'], ['errors']),
 ('referencia-rapida', 'Referencia rápida', 'Todo lo anterior en una página, para consultar.', ['8. Guía rápida', 'Las 40 palabras que más rinden', 'Y después'], []),
]
PATH = lambda s: f'aprender/{s}/'
def number(i):
    """a lesson number in Kaisu: its digits as signs, its words as sound"""
    g = {**{k + 1: w for k, w in enumerate('one two three four five six seven eight nine ten'.split())}, 11: 'ten one', 12: 'ten two'}[i]; return str(i), text.write(g)

# ---------- exercises: [{k: kind, q: question, ...}]
def pools():
    R = random.Random(7); ph = [r for r in D.rows('phrases')]; by = {}
    for r in ph: by.setdefault(r['level'], []).append({'t': text.write(r['gloss']), 'es': r['es'], 'g': r['gloss']})
    dl = [{'t': text.write(r['gloss']), 'es': r['es']} for r in D.rows('dialogues')]
    def pick(L, key, n=3):
        o = []
        for a in L:
            rest = sorted({x[key] for x in L if x[key] != a[key] and x['t'] != a['t'] and x['es'] != a['es']}); o.append((a, R.sample(rest, min(n, len(rest)))))
        return o
    mean = lambda L: [{'k': 'choose', 'q': '¿Qué quiere decir?', 'say': a['t'], 'show': 1, 'a': a['es'], 'o': o} for a, o in pick(L, 'es')]
    hear = lambda L: [{'k': 'choose', 'q': '¿Qué oyes?', 'say': a['t'], 'a': a['t'], 'o': o, 'lang': 'k', 'after': a['es']} for a, o in pick(L, 't')]
    src = docs.source('manual', 'es')[0]; letters = [(m[1], m[2]) for m in re.finditer(r'^\| ([a-z]{1,2}) \| /[^/]+/ \| ([^|]+) \|', src, re.M)]
    letters = [(a, re.sub(r'\*', '', b).strip()) for a, b in letters]; w = {a: next(x['form'] for x in sorted(roots().values(), key=lambda x: (len(x['form']), x['form'])) if (x['form'].startswith(a) if a != 's' and len(a) == 1 and a not in 'aeiou' else a in x['form'])) for a, _ in letters}
    syl = [('tja', 'tras t no va j'), ('pje', 'j no va antes de e'), ('pwa', 'tras p no va w'), ('two', 'w no va antes de o'), ('mas', 'una sílaba no termina en s'), ('mat', 'una sílaba no termina en t'), ('mail', 'tras ai, au, oi solo puede ir n'), ('ji', 'ji no existe'), ('wu', 'wu no existe'), ('a', 'toda sílaba empieza por consonante'), ('kap', 'una sílaba no termina en p')]
    S = set(P.syllables()); assert not [s for s, _ in syl if s in S]; good = [s for s in 'ka pja bjo hju twa gwe hwi man pol jek main laun hoi can' .split()]; assert all(s in S for s in good)
    sylq = [{'k': 'choose', 'q': f'¿Puede existir la sílaba «{s}»?', 'a': 'No', 'o': ['Sí'], 'after': why[0].upper() + why[1:] + '.', 'fix': 1} for s, why in syl] + [{'k': 'choose', 'q': f'¿Puede existir la sílaba «{s}»?', 'say': s, 'a': 'Sí', 'o': ['No'], 'fix': 1} for s in good]
    comp = [(c, x) for c, x in compounds().items() if c.count('-') == 1]; R.shuffle(comp); cq = []
    for c, x in sorted(comp, key=lambda e: e[0])[::9]:
        a, b = c.split('-'); es = x['gloss_es'].split(',')[0]; o = R.sample(sorted({y['gloss_es'].split(',')[0] for d, y in comp if d.split('-')[0] != a and y['gloss_es'] != x['gloss_es']}), 3); cq.append({'k': 'choose', 'q': f'{D.meaning(a, "es").capitalize()} + {D.meaning(b, "es")}: ¿qué es?', 'say': x['form'], 'show': 1, 'a': es, 'o': o})
    who = dict(M='yo', T='tú', L='él, ella', D='nosotros', G='ellos'); when = dict(I='ahora', A='pasado', U='futuro', E='condicional'); pq = []
    for p in who:
        for t in when:
            a = f'{who[p]}, {when[t]}'; o = R.sample([f'{who[x]}, {when[y]}' for x in who for y in when if (x == p) != (y == t)], 3); pq.append({'k': 'choose', 'q': '¿Quién y cuándo?', 'say': text.write(p + t), 'show': 1, 'a': a, 'o': o})
    order = [{'k': 'order', 'q': x['es'], 'a': x['t']} for l in '3456' for x in by[l] if 3 <= len(x['t'].split()) <= 8]
    err = [{'k': 'choose', 'q': m[3].strip().capitalize(), 'a': text.write(m[2]), 'o': [text.write(m[0])], 'lang': 'k', 'after': docs.MD.inline(re.sub(r'\{\{W: (\w+)\}\}', lambda y: text.write(y[1]), m[1]), None, docs.kaisu).strip() + '.'} for m in re.findall(r'^\| \{\{X: (.+?)\}\} \| (.+?) \| \{\{T: (.+?)\}\} (.+?) \|$', src, re.M)]
    assert len(err) >= 8 and len(letters) == 17, (len(err), len(letters))
    sg = [{'k': 'choose', 'q': '¿Qué sílaba es?', 'sign': s, 'a': s, 'o': R.sample([x for x in sorted(S) if x != s and len(x) == len(s) and sum(p != q for p, q in zip(x, s)) == 1], 3), 'lang': 'k'} for s in sorted(R.sample(sorted(s for s in S if len(s) <= 3), 40))]
    return dict(mean1=('Primeras palabras', mean(by['1'])), letters=('Las letras', [{'k': 'choose', 'q': f'¿Cómo suena la letra «{a}»?', 'say': w[a], 'a': b, 'o': [y for x, y in R.sample([z for z in letters if z[0] != a and z[1] != b], 3)]} for a, b in letters]), hear=('Oír y reconocer', hear(by['1'] + by['2'])), syllables=('¿Existe o no?', sylq), signs=('Leer los signos', sg), compounds=('¿Qué significan juntas?', cq), person=('Persona y tiempo', pq), order=('Ordena la oración', order), mean2=('¿Qué quiere decir?', mean(by['3'] + by['4'])), hear2=('Oír una frase', hear([x for x in dl if 2 <= len(x['t'].split()) <= 6])), errors=('¿Cuál es correcta?', err))
def quiz(k, P_): t, L = P_[k]; data = json.dumps(L, ensure_ascii=False).replace('</', '<\\/'); return f'<section class="quiz" data-quiz="{k}"><h2 id="practica">{t}</h2><noscript><p>Los ejercicios necesitan JavaScript.</p></noscript><script type="application/json">{data}</script></section>'

def build(url, labs, link, charts):
    """-> (path, html) of the index and of every lesson. link(anchor map) makes the link function of the documents"""
    src, f = docs.source('manual', 'es'); secs = MD.sections(src); title = {t: (l, b) for l, t, b in secs}; assert len(title) == len(secs), 'repeated headings'
    used = [s for L in LESSONS for s in L[3]]; left = [t for _, t, _ in secs[1:] if t not in used]; assert not left and len(set(used)) == len(used), ('sections of the manual without a lesson', left)
    where = {MD.slug(s): (PATH(L[0]), '' if i == 0 and title[s][0] == 2 else MD.slug(s)) for L in LESSONS for i, s in enumerate(L[3])}; EX = pools(); n = len(LESSONS)
    for i, (slug, t, d, S, extra) in enumerate(LESSONS, 1):
        here = PATH(slug); body = '\n\n'.join(('' if title[s][0] == 2 and j == 0 else f'## {s}\n\n') + title[s][1] for j, s in enumerate(S)); body = re.sub(r'^### (?!#)', '### ', body, flags=re.M)
        md = docs.expand(body, 'es', f, lambda k, a: url(k, a, here)); ids = {}; h = charts(MD.render(md, link(here, where), docs.kaisu, 0, ids), here)
        toc = [(k, v[1]) for k, v in ids.items() if v[0] == 2]; x = ''.join(labs[e[4:]] if e.startswith('lab-') else quiz(e, EX) for e in extra); dg, say = number(i)
        prev = f'<a class="btn" href="../{LESSONS[i - 2][0]}/" rel="prev">{LESSONS[i - 2][1]}</a>' if i > 1 else '<a class="btn" href="../">Todas las lecciones</a>'; nxt = f'<a class="btn main next" href="../{LESSONS[i][0]}/" rel="next">{LESSONS[i][1]}</a>' if i < n else '<a class="btn main next" href="../../traductor/">Traducir una frase</a>'
        dots = ''.join(f'<li><a href="../{L[0]}/" data-lesson="{L[0]}"{" aria-current=page" if q == i else ""} aria-label="Lección {q}: {L[1]}" title="{L[1]}">{q}</a></li>' for q, L in enumerate(LESSONS, 1))
        head = f'<nav class="steps" aria-label="Lecciones"><ol>{dots}</ol></nav><header class="title lesson"><button class="bigsign" type="button" data-say="{say}" aria-label="Lección {i}. Escuchar el número: {say}">{signs.svg(dg)}</button><div><p class="kick">Lección {i} de {n}</p><h1>{t}</h1><p class="lead">{d}</p></div></header>'
        side = f'<nav class="toc" aria-label="En esta lección"><p>En esta lección</p><ul>{"".join(f"<li><a href=#{k}>{MD.inline(v, None, docs.kaisu)}</a></li>" for k, v in toc)}</ul></nav>' if len(toc) > 2 else ''
        yield here, page(here, f'{t}, lección {i}', f'Lección {i} del curso de Kaisu. {d}', f'{head}<div class="lesson-body{" with-toc" if side else ""}">{side}<article>{h}{x}<div class="acts end">{prev}{nxt}</div><p class="src">Texto del <a href="{REPO}/blob/main/docs/es/manual.md">manual oficial</a>. <a href="{REPO}/edit/main/docs/source/es/manual.md">Proponer un cambio</a>.</p></article></div>', scripts=('js/learn.js',), cls='p-lesson')
    intro = docs.expand(secs[0][2], 'es', f, lambda k, a: url(k, a, 'aprender/')); intro = MD.render(intro, link('aprender/', where), docs.kaisu)
    rows = ''.join(f'<li><a href="{L[0]}/" data-lesson="{L[0]}">{signs.svg(number(q)[0])}<span><b>{q}. {L[1]}</b><span>{L[2]}</span></span></a></li>' for q, L in enumerate(LESSONS, 1))
    yield 'aprender/', dict(intro=intro, rows=rows)
