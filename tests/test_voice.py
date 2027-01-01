"""The voice of the website: the same sounds as the official phonology, a recorded take for everything that can be said, and a synthesiser that covers the rest. Nothing here says how it sounds to a person. Needs Node."""
import json, os, shutil, subprocess, unittest
from common import RA
from kaisu import phonology as P, text, lexicon as L
NODE = shutil.which('node'); J = RA + '/site/js/voice/'
def node(js, data=None): r = subprocess.run([NODE, '--input-type=module', '-e', f"import * as P from {json.dumps('file://' + J + 'phonetics.js')};import * as S from {json.dumps('file://' + J + 'formant.js')};const I=JSON.parse((await import('fs')).readFileSync(0,'utf8'));const out=x=>console.log(JSON.stringify(x));{js}"], input=json.dumps(data), capture_output=True, text=True); assert r.returncode == 0, r.stderr[-900:]; return json.loads(r.stdout)
IX = json.load(open(RA + '/site/audio/index.json', encoding='utf8'))
@unittest.skipUnless(NODE, 'Node is not installed')
class Phonetics(unittest.TestCase):
    def test_same_syllables(s): s.assertEqual(sorted(node('out(P.SYLLABLES)')), sorted(P.SYLLABLES)); s.assertEqual(sorted(node('out(P.RIMES)')), sorted(P.RIMES))
    def test_same_transcription(s):
        W = sorted(L.by_form()) + sorted(P.SYLLABLES); s.assertEqual(node('out(I.map(P.ipa))', W), [P.ipa(w).strip('/') for w in W])
    def test_sentences_become_their_words(s):
        G = [r['example_gloss'] for r in L.roots().values()]
        dot = lambda x: x.replace('.', '')         # the official transcription does not divide names
        for g, p in zip(G, node('out(I.map(P.plan))', [text.write(g) for g in G])): s.assertEqual([p['unknown'], dot(' '.join(w['ipa'] for x in p['groups'] for w in x['words']))], [[], dot(text.pronounce(g))], g)
    def test_refuses_what_cannot_be_said(s):
        for w, p in zip(W := ['pizza', 'sal', 'jin', 'wul', 'mat', 'tjan', 'ail', 'kwa', 'hola5'], node('out(I.map(P.plan))', W)): s.assertEqual(p['unknown'], [w])
@unittest.skipUnless(NODE, 'Node is not installed')
class Synthesiser(unittest.TestCase):
    """every syllable gives a clean wave, and the measured resonances of the vowels are in the right order"""
    def test_every_syllable(s):
        r = node('out(I.map(w=>{const a=S.synthesize(P.plan(w).groups[0].words).samples??S.synthesize(P.plan(w).groups[0].words);let m=0,e=0;for(const x of a){if(!Number.isFinite(x))return [w,"nan"];m=Math.max(m,Math.abs(x));e+=x*x}return [w,a.length/S.RATE,m,Math.sqrt(e/a.length)]}))', sorted(P.SYLLABLES))
        for w, d, *x in r: s.assertNotEqual(d, 'nan', w); s.assertTrue(.1 < d < 1.2 and .1 < x[0] <= 1 and x[1] > .01, (w, d, x))
class Bank(unittest.TestCase):
    def test_a_take_for_everything(s):
        U = IX['units']; need = set(P.SYLLABLES) | {'s' + r for r in P.RIMES} | set(L.by_form()); s.assertEqual(sorted(need - set(U)), [])
        W = set(L.by_form()) | set(P.GRID); s.assertEqual(sorted(w for w in W if 'm' not in U[w]), [], 'words need a take for the inside of a phrase'); s.assertTrue(all('c' in x for x in U.values()))
    def test_files_match_the_index(s):
        for k, n in IX['files'].items(): s.assertEqual(os.path.getsize(f'{RA}/site/audio/{k}.mp3'), n, k); s.assertLess(n, 200_000, k)
        s.assertEqual({f[:-4] for f in os.listdir(RA + '/site/audio') if f.endswith('.mp3')}, set(IX['files']))
        for u, t in IX['units'].items(): s.assertIn(u[0] + next(x for x in u if x in 'ieaou'), IX['files']); s.assertTrue(all(a >= .4 and .05 < d < 1.6 for a, d in t.values()), (u, t))
if __name__ == '__main__': unittest.main()
