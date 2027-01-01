"""Builds the website in site/dist.   python3 site/build.py [--out folder]
Needs Python 3.11 and Node (the home page shows sentences translated by the real translator). Everything comes from the official sources: see docs/en/website.md"""
import csv, hashlib, html, json, os, re, shutil, sys, time
T0 = time.time(); HERE = os.path.dirname(os.path.abspath(__file__)); RA = os.path.dirname(HERE); sys.dont_write_bytecode = True; sys.path[:0] = [HERE, RA, RA + '/tools']
from builder import docs, layout, pages
from kaisu import text
from kaisu.lexicon import roots, compounds
OUT = os.path.abspath(sys.argv[sys.argv.index('--out') + 1]) if '--out' in sys.argv else HERE + '/dist'; layout.VERSION = open(RA + '/VERSION').read().strip()
def put(p, s):
    f = f'{OUT}/{p}'; os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f, 'wb' if isinstance(s, bytes) else 'w', **({} if isinstance(s, bytes) else {'encoding': 'utf8'})) as h: h.write(s)
def js(o): return json.dumps(o, ensure_ascii=False, separators=(',', ':'))
if os.path.isdir(OUT):
    if os.listdir(OUT) and not os.path.exists(OUT + '/.kaisu-site'): raise SystemExit(f'{OUT} is not a folder made by this program')
    shutil.rmtree(OUT)
put('.kaisu-site', ''); put('.nojekyll', '')

# pages
made = {}
for f in pages.ALL:
    for a, h in f():
        p = a if a.endswith('.html') else a + 'index.html'; assert p not in made, p; made[p] = h; put(p, h)

# parts that are copied
for d in ('css', 'js', 'fonts', 'audio'): shutil.copytree(f'{HERE}/{d}', f'{OUT}/{d}')
shutil.copytree(f'{HERE}/static', OUT, dirs_exist_ok=True); os.remove(OUT + '/js/sw.js')
for f in ('grammar', 'names', 'spanish', 'to-kaisu', 'to-spanish', 'confirm', 'semantics', 'engine'): shutil.copy(f'{RA}/tools/translator/src/{f}.js', f'{OUT}/js/translate/{f}.js')
os.makedirs(OUT + '/data', exist_ok=True); shutil.copy(RA + '/tools/translator/data.json', OUT + '/data/translator.json'); shutil.copy(RA + '/script-assets/spec/glyphs.json', OUT + '/data/glyphs.json')
os.makedirs(OUT + '/descargas'); [shutil.copy(f'{RA}/script-assets/font/Columna-{x}.ttf', OUT + '/descargas/') for x in ('Regular', 'Amplia')]

# data
R, C = roots(), compounds(); D = docs.D; full = {w['id']: w for w in json.load(open(RA + '/dictionary/dictionary.json', encoding='utf8'))['words']}; form = lambda i: R[i]['form'] if i in R else C[i]['form']
MEANING = {h['compound']: h for h in csv.DictReader(open(RA + '/dictionary/meaning-history.csv', encoding='utf8'))}
def entry(w):
    o = dict(w=w['word'], p=w['pronunciation'].strip('/'), c=w['class'], es=w['meanings']['es'], en=w['meanings']['en'])
    if w['type'] == 'compound': o['k'] = 'c'; o['parts'] = [form(x) for x in w['parts']]; h = MEANING.get(w['id'], {}).get; o.update({'d': w['definition']['es']} if 'definition' in w else {}); o.update({'corrected': dict(was=[h('es_before'), h('version'), h('decision')]), 'decided': dict(was=[h('es_before'), h('version'), h('decision'), 1]), 'pending': dict(rev=[h('reason_es'), h('decision')])}.get(h('result'), {})); return o
    o.update(k='r', f=w['field'], d=w['definition']['es'])
    if w.get('frame'): o['fr'] = w['frame']
    if w.get('example'): o['ex'] = [w['example']['kaisu'], w['example']['es']]
    for a, b in (('near', 'n'), ('opposite', 'o')):
        if w.get(a): o[b] = [form(x) for x in w[a]]
    return o
put('data/dictionary.json', js(dict(version=layout.VERSION, words=[entry(w) for w in full.values()], classes=D.CLASS['es'], fields=pages.FIELD, frames={'i': 'nada; si se le añade una cosa, el sujeto hace que ocurra', 't': 'una cosa', 'd': 'quien recibe y una cosa', 'c': 'una oración completa', 'v': 'otro evento de la misma persona', 'w': 'una oración que es el efecto', 'b': 'lo que completa: cualidad, cosa o evento', 'm': 'el lugar adonde va, o para qué', 'q': 'una pregunta indirecta'})))
def short(i, l): return D.meaning(i, l) if i in R else (C[i]['gloss_es'] if l == 'es' else C[i]['gloss_en']).split(',')[0]
for l in ('es', 'en'):
    m = {form(i): short(i, l) for i in (*R, *C)}
    for p in 'MTLDGC':
        for t in 'IAUEO': m[text.write(p + t)] = (D.OBJ[l][p] if t == 'O' and p != 'C' else D.PER[l][p] + ('' if t == 'O' else ', ' + D.TEN[l][t]))
    put(f'data/words-{l}.json', js(m))
put('data/rules.json', js({r['id']: [r['title']['es'], r['text']['es']] for r in json.load(open(RA + '/rules/rules.json', encoding='utf8'))['rules']}))
P = [r for r in csv.DictReader(open(RA + '/benchmarks/corpus/parallel.tsv', encoding='utf8'), delimiter='\t', quoting=csv.QUOTE_NONE)]; N = {r['id']: r for r in csv.DictReader(open(RA + '/benchmarks/results/per-item.csv', encoding='utf8'))}; L = ('kaisu', 'en', 'es', 'zh', 'tr', 'vi', 'eo')
put('data/messages.json', js([dict(c=r['category'], s=r['source'], t={x: r[x] for x in L}, n={x: int(N[r['id']][x + '_syllables']) for x in L}) for r in P]))

# for search engines and for use without a connection
web = [a[:-10] for a in made if a.endswith('index.html')]; put('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{layout.SITE}{a}</loc></url>\n' for a in web) + '</urlset>\n'); put('robots.txt', f'User-agent: *\nAllow: /\nSitemap: {layout.SITE}sitemap.xml\n')
put('manifest.webmanifest', json.dumps(dict(name='Kaisu', short_name='Kaisu', description='Curso, diccionario y traductor de Kaisu, un idioma construido.', lang='es', start_url='./', scope='./', display='standalone', background_color='#F7F8FB', theme_color='#17255A', icons=[dict(src='icon-192.png', sizes='192x192', type='image/png'), dict(src='icon-512.png', sizes='512x512', type='image/png'), dict(src='icon-mask.png', sizes='512x512', type='image/png', purpose='maskable')]), ensure_ascii=False, indent=1))
files = sorted(os.path.relpath(os.path.join(a, f), OUT) for a, _, F in os.walk(OUT) for f in F); H = hashlib.sha256()
for f in files: H.update(f.encode()); H.update(open(f'{OUT}/{f}', 'rb').read())
core = [f for f in files if re.match(r'(css|js|fonts|data)/', f) and not f.endswith('.txt') and 'messages' not in f] + ['icon.svg', 'manifest.webmanifest'] + ['', 'aprender/', 'diccionario/', 'traductor/', 'escritura/', 'pronunciacion/', 'benchmarks/', 'acerca/', 'contribuir/', '404.html'] + [a for a in web if a.startswith('aprender/') and a != 'aprender/']
put('sw.js', open(HERE + '/js/sw.js', encoding='utf8').read().replace("'@VERSION'", json.dumps(H.hexdigest()[:12])).replace("'@CORE'", js(core)))
size = sum(os.path.getsize(f'{OUT}/{f}') for f in files); print(f'{len(made)} pages, {len(files)} files, {size / 1048576:.1f} MB in {time.time() - T0:.1f} s: {OUT}')
