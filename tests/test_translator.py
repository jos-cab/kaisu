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
        m = node("console.log(JSON.stringify(I.map(t=>F.translate(t)[0].options[0].gloss)))", ['Preparé la cena.', 'Preparé el almuerzo.']); s.assertIn('food-evening', m[0]); s.assertNotIn('food-evening', m[1])                 # CLD-42
        r = node("console.log(JSON.stringify(B.translate(I)[0].es))", 'hwen-junsi li lai.'); s.assertIn('cena', r); s.assertNotIn('almuerzo', r)
    def test_reviewed_meanings(s):
        """the translator follows the meanings that were corrected (CLD-44 to CLD-46)"""
        g = lambda *x: node("console.log(JSON.stringify(I.map(t=>{const r=F.translate(t)[0];return r.ok?r.options[0].gloss:null})))", list(x))
        s.assertEqual(g('Mi vecino es tacaño.', 'No logro dormir.', 'Consiguió abrir la puerta.'), [None] * 3); s.assertEqual(g('El rey es cruel.', 'Es un hecho.', 'La verdad es importante.'), ['king LI opp-nice .', 'LI thing-true .', 'property-true LI important .'])
        b = [node("const r=B.translate(I)[0];console.log(JSON.stringify([r.es,r.notes.join(' ')]))", x) for x in ('li nal-gjal.', 'li jain-lai.', 'li mjak-mjau.')]
        s.assertEqual([y for x, _ in b for y in ('tacaño', 'logr', 'verdad') if y in x], [])
    def test_transmit_is_only_for_speech(s):
        """«transmitir» is pjan-bjan for a voice or a spoken message, never for data, and never for a phone call (CLD-47)"""
        g = lambda *x: node("console.log(JSON.stringify(I.map(t=>{const r=F.translate(t)[0];return r.ok?r.options[0].gloss:r.error})))", list(x))
        s.assertEqual(g('La radio transmite la voz.', 'Ellos transmiten un mensaje.', 'La radio transmite.', 'Quiero llamar por teléfono a Ana.'), ['machine-voice speak-machine voice .', 'GI speak-machine message .', 'machine-voice speak-machine .', 'MI want call ==Hana .'])
        for e in g('El ordenador transmite datos.', 'Ellos transmiten música.', 'El cable transmite electricidad.', 'La música que transmiten es buena.', 'Quiero transmitir datos.', 'Transmiten la voz y la música.'): s.assertIn('solo tiene palabra para la voz', e)
        es, n = node("const r=B.translate(I)[0];console.log(JSON.stringify([r.es,r.notes.join(' ')]))", 'gi pjan-bjan poi.'); s.assertIn('ransmiten', es); s.assertNotIn('teléfono', es); s.assertIn('No es transmitir datos en general', n)
    def test_meaning_keeps_everything(s):
        """gloss -> language-independent meaning -> gloss: nothing is lost"""
        g = [x for _, _, x in corpus(*ALL) if x.count('"') % 2 == 0]; r = json.loads(subprocess.run([NODE, '-e', f"const T={json.dumps(T)},K=require(T+'src/grammar.js'),M=require(T+'src/semantics.js'),D=require(T+'data.json');K.load(D);const I=JSON.parse(require('fs').readFileSync(0,'utf8')),n=x=>x.replace(/\\s+/g,' ').trim();console.log(JSON.stringify(I.map(g=>{{try{{const a=M.fromGloss(g);return [!!a,a&&n(M.toGloss(JSON.parse(JSON.stringify(a))))===n(g)]}}catch(e){{return [false,String(e.message)]}}}})))"], input=json.dumps(g), capture_output=True, text=True).stdout)
        s.assertEqual([(x, y) for x, (a, y) in zip(g, r) if a and y is not True][:5], []); 
        def py(x):
            try: return all(G.parse(y)[0] for y in G.sentences(x))
            except G.GlossError: return False
        s.assertEqual([x for x, (a, _) in zip(g, r) if not a and py(x)], [])
    def test_no_engine_can_invent(s):
        """an engine only proposes: the official grammar and dictionary decide, and what is not verified says so"""
        def run(c, src='Quiero agua.'): return json.loads(subprocess.run([NODE, '-e', f"const T={json.dumps(T)},K=require(T+'src/grammar.js'),F=require(T+'src/to-kaisu.js'),B=require(T+'src/to-spanish.js'),E=require(T+'src/engine.js'),D=require(T+'data.json');K.load(D);F.init(D);B.init(D);E.register({{id:'fake',name:'Fake model',kind:'model',needs:'network',toKaisu:async t=>[{{source:t,candidates:{json.dumps(c)}}}]}});Promise.resolve(E.translate({json.dumps(src)},{{engine:'fake'}})).then(r=>console.log(JSON.stringify(r.sentences[0])))"], capture_output=True, text=True, check=True).stdout)
        for bad in ('MI want blorg .', 'want MI water MI .', 'MI MI MI .', 'zzz'): r = run([dict(gloss=bad)]); s.assertEqual((r['status'], r['options']), ('none', []), bad); s.assertTrue(r['refused'] and r['problem'], bad)
        r = run([dict(gloss='MI want blorg .'), dict(gloss='MI want water .')]); s.assertEqual((r['options'][0]['text'], len(r['refused'])), ('mi wal man.', 1)); s.assertEqual(r['status'], 'unchecked', 'what a model proposes is never given as verified'); s.assertIn('model', [w['code'] for w in r['options'][0]['warnings']])
        r = run([dict(gloss='MI see house .')]); s.assertIn('differs', [w['code'] for w in r['options'][0]['warnings']], 'a correct sentence that says something else is marked')
if __name__ == '__main__': unittest.main()
