"""The website: it builds from the official sources, its links lead somewhere, its examples are grammatical and its signs are the official ones. The behaviour in a browser is checked by tests/browser.mjs."""
import contextlib, glob, html, io, json, os, re, runpy, shutil, subprocess, sys, tempfile, unittest, warnings, xml.etree.ElementTree as ET
from html.parser import HTMLParser
from common import RA
from kaisu import phonology as P, lexicon as L
OUT = tempfile.mkdtemp(prefix='kaisu-site-'); BASE = 'https://jos-cab.github.io/kaisu/'
def read(f):
    with open(f, encoding='utf8') as h: return h.read()
def setUpModule():
    old, sys.argv = sys.argv, ['build.py', '--out', OUT]; sys.path.insert(0, RA + '/site')
    warnings.simplefilter('ignore', ResourceWarning)
    with contextlib.redirect_stdout(io.StringIO()): runpy.run_path(RA + '/site/build.py', run_name='__main__')
    sys.argv = old; Site.P = {os.path.relpath(f, OUT): Page(read(f)) for f in glob.glob(OUT + '/**/*.html', recursive=True)}
def tearDownModule(): shutil.rmtree(OUT)
class Page(HTMLParser):
    VOID = set('area base br col embed hr img input link meta source track wbr path rect circle line'.split())
    def __init__(s, src): super().__init__(); s.src = src; s.links = []; s.ids = []; s.say = []; s.tags = []; s.open = []; s.bad = []; s.names = []; s.feed(src); s.close()
    def handle_starttag(s, t, a):
        a = dict(a); s.tags.append((t, a)); s.links += [a[k] for k in ('href', 'src') if k in a]; s.ids += [a['id']] if 'id' in a else []; s.say += [a['data-say']] if 'data-say' in a else []
        if t not in s.VOID: s.open.append(t)
    def handle_startendtag(s, t, a): s.handle_starttag(t, a); s.open.pop() if t not in s.VOID else None
    def handle_endtag(s, t):
        if t in s.VOID: return
        if not s.open or s.open[-1] != t: s.bad.append((t, s.getpos()))
        if t in s.open:
            while s.open.pop() != t: pass
class Site(unittest.TestCase):
    P = {}
    def test_sections(s):
        for p in ('', 'aprender/', 'diccionario/', 'diccionario/lista/', 'traductor/', 'benchmarks/', 'escritura/', 'pronunciacion/', 'acerca/', 'contribuir/', 'en/'): s.assertIn(p + 'index.html', s.P)
        s.assertEqual(len([p for p in s.P if re.match(r'aprender/[^/]+/index', p)]), 12)
    def test_well_formed(s):
        for p, x in s.P.items(): s.assertEqual((x.bad, x.open), ([], []), p); s.assertEqual(len(x.ids), len(set(x.ids)), (p, sorted({i for i in x.ids if x.ids.count(i) > 1})))
    def test_every_link_leads_somewhere(s):
        for p, x in s.P.items():
            for l in x.links:
                l = html.unescape(l)
                if re.match(r'(https?:|mailto:|data:|blob:)', l) and not l.startswith(BASE): continue
                if p == '404.html': s.assertTrue(l.startswith(('/kaisu/', BASE, '#')), l); l = l.replace('/kaisu/', './', 1) if l.startswith('/kaisu/') else l
                else: s.assertFalse(l.startswith('/'), (p, l))
                u, _, a = l.replace(BASE, '\0', 1).partition('#'); u = u.partition('?')[0]; f = os.path.normpath(os.path.join(os.path.dirname(p), u)) if u and u[0] != '\0' else u[1:] or '.' if u else p
                if os.path.isdir(f'{OUT}/{f}'): s.assertTrue(u.endswith(('/', '.')) or not u[1:], (p, l, 'without the final slash')); f = os.path.normpath(f + '/index.html')
                s.assertTrue(os.path.isfile(f'{OUT}/{f}'), (p, l))
                if a and not f.startswith('diccionario/index'): s.assertIn(a, s.P[f].ids, (p, l))
    def test_links_to_the_repository_exist(s):
        for p, x in s.P.items():
            for l in x.links:
                m = re.match(r'https://github\.com/jos-cab/kaisu/(?:blob|tree)/main/([^#?]*)', html.unescape(l))
                if m: s.assertTrue(os.path.exists(f'{RA}/{m[1]}'), (p, l))
    def test_what_it_says_is_kaisu(s):
        """whatever can be heard is made of valid words; names may join any syllables"""
        W = {w for x in s.P.values() for t in x.say for w in re.findall(r"[^\s.,?!:;«»‹›()…-]+", t)}; s.assertGreater(len(W), 700)
        s.assertEqual([w for w in sorted(W) if not (P.syllabify(w.lower()) if w[0].isupper() else P.is_valid(w) or w[0] == 's' and w[1:] in P.RIMES)], [])
    def test_dictionary_is_the_official_one(s):
        D = json.loads(read(OUT + '/data/dictionary.json'))['words']; O = json.loads(read(RA + '/dictionary/dictionary.json')); R, C = L.roots(), L.compounds()
        s.assertEqual(sorted(e['w'] for e in D if e['k'] == 'r'), sorted(r['form'] for r in R.values())); s.assertEqual(len([e for e in D if e['k'] == 'c']), len(C)); s.assertEqual(len({e['w'] for e in D}), len(D)); s.assertTrue(all(e['es'] and e['en'] and e['p'] for e in D))
        W = {e['w'] for e in D}; s.assertEqual([(e['w'], x) for e in D for x in e.get('n', []) + e.get('o', []) + e.get('parts', []) if x not in W], [])
    def test_dictionary_shows_the_reviewed_meanings(s):
        D = {e['w']: e for e in json.loads(read(OUT + '/data/dictionary.json'))['words']}; s.assertEqual({w: e['was'] for w, e in D.items() if 'was' in e}['nal-gjal'], ['cruel, tacaño', '1.0.3', 'CLD-44'])
        s.assertEqual([w for w, e in D.items() if 'rev' in e], []); s.assertEqual(D['pjan-bjan']['was'], ['llamar por teléfono, transmitir', '1.0.4', 'CLD-47', 1]); s.assertIn('No es transmitir datos', D['pjan-bjan']['d']); s.assertEqual({w: ' '.join(D[x]['p'] for x in e['parts']) for w, e in D.items() if e.get('parts')}, {w: e['p'] for w, e in D.items() if e.get('parts')}); s.assertTrue(os.path.exists(OUT + '/referencia/decisiones/index.html'))
    def test_same_signs_as_the_official_renderer(s):
        from builder import signs; N = shutil.which('node')
        if not N: s.skipTest('Node is not installed')
        T = [e['ex'][0] for e in json.loads(read(OUT + '/data/dictionary.json'))['words'] if e.get('ex')][::4] + ['Kaisu', 'lol-lil', 'Hana?', 'mi wal man, hik mi twin-hwen.']
        r = subprocess.run([N, '--input-type=module', '-e', f"import fs from 'fs';import {{setSigns,svg}} from {json.dumps('file://' + RA + '/site/js/signs.js')};setSigns(JSON.parse(fs.readFileSync({json.dumps(OUT + '/data/glyphs.json')},'utf8')));console.log(JSON.stringify(JSON.parse(fs.readFileSync(0,'utf8')).map(t=>svg(t))))"], input=json.dumps(T), capture_output=True, text=True); s.assertEqual(r.returncode, 0, r.stderr[-600:]); shape = lambda x: re.findall(r' (?:d|x|y|width|height|viewBox)="([^"]*)"', x or '')
        for t, a in zip(T, json.loads(r.stdout)): s.assertEqual(shape(a), shape(signs.svg(t)), t)
    def test_each_page_says_what_it_is(s):
        T = {}
        for p, x in s.P.items():
            t = re.search(r'<title>(.*?)</title>', x.src)[1]; m = {a.get('name') or a.get('property'): a.get('content') for k, a in x.tags if k == 'meta'}; s.assertEqual(len([1 for k, _ in x.tags if k == 'h1']), 1, p); s.assertEqual(x.tags[0][1].get('lang'), 'en' if p.startswith('en/') else 'es', p)
            if p != '404.html': s.assertNotIn(t, T, (p, T.get(t))); T[t] = p; s.assertTrue(30 <= len(m.get('description') or '') <= 200, (p, m.get('description'))); s.assertTrue(m.get('og:image', '').startswith(BASE) and m.get('og:title') and m.get('og:url'), p); s.assertIn(('link', BASE + p.replace('index.html', '')), [(k, a.get('href')) for k, a in x.tags if a.get('rel') == 'canonical'], p)
    def test_controls_have_a_name(s):
        for p, x in s.P.items():
            for k, a in x.tags:
                if k == 'img': s.assertIn('alt', a, p)
                if k == 'button' and 'play' in (a.get('class') or ''): s.assertTrue(a.get('aria-label'), (p, a))
                if k in ('input', 'select', 'textarea') and a.get('type') != 'radio': s.assertTrue(a.get('aria-label') or f'for="{a.get("id")}"' in x.src, (p, a))
    def test_sitemap_and_offline_list(s):
        U = [x[0].text for x in ET.parse(OUT + '/sitemap.xml').getroot()]; s.assertEqual({u.replace(BASE, '') + 'index.html' for u in U}, set(s.P) - {'404.html'}); s.assertIn('sitemap.xml', read(OUT + '/robots.txt'))
        for f in json.loads(re.search(r'CORE = (\[.*?\])', read(OUT + '/sw.js'))[1]): s.assertTrue(os.path.isfile(f'{OUT}/{f}' + ('index.html' if f.endswith('/') or not f else '')), f)
        for i in json.loads(read(OUT + '/manifest.webmanifest'))['icons']: s.assertTrue(os.path.isfile(OUT + '/' + i['src']))
    def test_same_sources_give_the_same_site(s):
        """the version of the offline copy must change only when something changed"""
        d = tempfile.mkdtemp(prefix='kaisu-site-')
        try: subprocess.run([sys.executable, '-B', RA + '/site/build.py', '--out', d], check=True, capture_output=True, env={**os.environ, 'PYTHONHASHSEED': '7'}); s.assertEqual(read(d + '/sw.js'), read(OUT + '/sw.js'))
        finally: shutil.rmtree(d)
    def test_light_enough(s):
        z = lambda f: os.path.getsize(f'{OUT}/{f}'); s.assertLess(sum(z(f) for f in ('index.html', 'css/site.css', 'js/app.js', 'js/home.js', 'js/signs.js', 'data/glyphs.json')) / 1024, 200); s.assertLess(max(os.path.getsize(f) for f in glob.glob(OUT + '/**/*', recursive=True) if os.path.isfile(f)) / 1024, 1100)
    def test_nothing_private_and_nobody_else(s):
        for f in glob.glob(OUT + '/**/*', recursive=True):
            if f.endswith(('.html', '.js', '.css', '.json', '.xml', '.txt', '.webmanifest')):
                t = read(f); s.assertIsNone(re.search(r'/home/\w|notion\.(so|com|site)|[\w.]+@(gmail|hotmail|outlook)\.|ghp_|github_pat_|Bearer ', t), f); s.assertEqual([l for l in re.findall(r'(?:src|href)="(https?://[^"]+)"', t) if re.search(r'\.(js|css|woff2?|png|mp3)$', l) and not l.startswith(BASE)], [], f)
if __name__ == '__main__': unittest.main()
