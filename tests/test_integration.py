"""The whole path: gloss -> text -> gloss, sound without pauses -> words, the command line, and retired rules."""
import contextlib, io, re, unittest
from common import *; from kaisu import text, grammar as G, phonology as F; from kaisu.lexicon import roots
from kaisu import __main__ as cli
def ej():
    yield from corpus(*ALL)
    for r in roots().values(): yield 'dictionary', r['id'], r['example_gloss']
class Integration(unittest.TestCase):
    def test_text_round_trip(s):
        for f, i, g in ej():
            if i == 'X': continue
            t = text.write(g); g2 = text.read(t)
            with s.subTest(f=f, i=i): s.assertEqual(text.write(g2), t); '=' in g or s.assertEqual(g2, g)
    def test_speech_without_pauses(s):
        """between two punctuation marks, words said in a row separate on their own (names aside, which carry a mark)"""
        k = 0
        for f, i, g in ej():
            if i == 'X': continue
            for tr in re.split(r' ?[.,?!:;()"] ?', g):
                p = [w for w, c in text.spoken_words(tr) if c == 'palabra']; s.assertEqual(F.split_words(''.join(p)), p); k += len(p)
        s.assertGreater(k, 4000)
    def test_structure_survives(s):
        """reading the written text gives the same structure"""
        for f, i, g in corpus('regression', 'blind'):
            if '=' in g: continue
            s.assertEqual([G.parse(o) for o in G.sentences(g)], [G.parse(o) for o in G.sentences(text.read(text.write(g)))])
    def run_cli(s, *a):
        o, e = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(o), contextlib.redirect_stderr(e): c = cli.main(list(a))
        return c, o.getvalue(), e.getvalue()
    def test_command_line(s):
        out = lambda *a: s.run_cli(*a)[1]
        s.assertEqual(out('write', 'MI want water .').split('\n')[0], 'mi wal man.'); s.assertIn('[water]', out('search', 'agua')); s.assertIn('[water]', out('search', 'water')); s.assertIn('agua', out('read', 'mi wal man.', '--spanish'))
        s.assertEqual(out('split', 'miwalman').strip(), 'mi wal man'); s.assertEqual(s.run_cli('check', 'mi wal man.')[0], 0); s.assertIn('subject', out('parse', 'mi wal man.')); s.assertEqual(s.run_cli('number', '12')[0], 0); s.assertEqual(out('name', 'ana').split()[0], 'Hana'); s.assertIn('3 words, 3 syllables', out('measure', 'MI want water .'))
    def test_retired_rules(s):
        """the validator rejects the rules and forms of earlier versions"""
        for t in ('pesin kanan katin tasokin.', 'mi man wal.', 'wal mi man.', 'mo li wal man.', 'mi wal blor.'): s.assertEqual(s.run_cli('check', t)[0], 1, t)
        for g in ('!0 rain', 'Ana ~1 eat TIME:past', 'MI CAUS eat', 'TIN eat .', 'MAN eat .'): s.assertEqual(s.run_cli('check', g)[0], 1, g)
if __name__ == '__main__': unittest.main()
