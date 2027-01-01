"""The translator runs in JavaScript with its own copy of the grammar: it must agree with the official one in Python. Needs Node; without it these tests are skipped."""
import json, os, shutil, subprocess, sys, unittest
from common import RA, corpus, ALL
from kaisu import grammar as G, text
T = RA + '/tools/translator/'; NODE = shutil.which('node')
def node(js, data): return json.loads(subprocess.run([NODE, '-e', f"const T={json.dumps(T)};const K=require(T+'src/grammar.js'),F=require(T+'src/to-kaisu.js'),B=require(T+'src/to-spanish.js'),D=require(T+'data.json');K.load(D);F.init(D);B.init(D);const I=JSON.parse(require('fs').readFileSync(0,'utf8'));{js}"], input=json.dumps(data), capture_output=True, text=True, check=True, timeout=120).stdout)
@unittest.skipUnless(NODE, 'Node is not installed')
class Translator(unittest.TestCase):
    def test_built_page_up_to_date(s):
        sys.path.insert(0, T); import build as B; s.assertEqual(json.load(open(T + 'data.json', encoding='utf8')), json.loads(json.dumps(B.build()))); s.assertEqual(open(T + 'kaisu.html', encoding='utf8').read(), B.page(B.build()))
    def test_same_grammar_as_python(s):
        g = [x for _, _, x in corpus(*ALL)]
        def py(x):
            try: o = G.sentences(x); return bool(o) and all(G.parse(y)[0] for y in o)
            except G.GlossError: return False
        js = node("console.log(JSON.stringify(I.map(g=>{try{const o=K.sentences(g);return o.length>0&&o.every(x=>K.parse(x)[0]>0)}catch(e){return false}})))", g); s.assertEqual([(a, x) for a, x in zip(js, g)], [(py(x), x) for x in g])
    def test_what_it_gives_is_grammatical(s):
        import csv
        es = [r['example_es'] for r in csv.DictReader(open(RA + '/dictionary/roots.csv', encoding='utf8'))] + [r['es'] for r in csv.DictReader(open(RA + '/examples/phrases.tsv', encoding='utf8'), delimiter='\t', quoting=csv.QUOTE_NONE)]
        o = node("console.log(JSON.stringify(I.map(t=>F.translate(t).flatMap(r=>r.ok?r.options.map(o=>o.gloss):[]))))", es); n = 0
        for t, gs in zip(es, o):
            for g in gs: n += 1; s.assertTrue(all(G.parse(x)[0] for x in G.sentences(g)), (t, g))
        s.assertGreater(n, 600)
    def test_says_what_is_missing(s):
        r = node("console.log(JSON.stringify(I.map(t=>F.translate(t)[0])))", ['La máquina zumba.', 'Blorg el fnord.']); s.assertFalse(r[0]['ok']); s.assertIn('zumba', r[0]['error']); s.assertFalse(r[1]['ok'])
    def test_known_translations(s):
        K = {'Quiero agua.': 'mi wal man.', '¿Tienes agua?': 'ti cuk man hjan?', 'El perro duerme.': 'mansai gun.', 'No sé.': 'mi joi col.'}
        for (a, b), r in zip(K.items(), node("console.log(JSON.stringify(I.map(t=>F.translate(t)[0].options[0].text)))", list(K))): s.assertEqual(r, b, a)
        s.assertIn('agua', node("console.log(JSON.stringify(B.translate(I)[0].es))", 'mi wal man.'))
if __name__ == '__main__': unittest.main()
