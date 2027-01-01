"""The rules in rules/rules.json: every example is a correct sentence and is written as the program writes it."""
import json, unittest
from common import *; from kaisu import grammar as G, text
D = json.load(open(RA + '/rules/rules.json', encoding='utf8'))
class Rules(unittest.TestCase):
    def test_complete(s):
        ids = [r['id'] for r in D['rules']]; s.assertEqual(len(ids), len(set(ids)))
        for r in D['rules']: s.assertTrue(all(r[k][l] for k in ('title', 'text') for l in ('en', 'es')), r['id'])
    def test_examples(s):
        for r in D['rules']:
            for e in r['examples']:
                with s.subTest(rule=r['id'], gloss=e['gloss']): s.assertEqual(text.write(e['gloss']), e['kaisu']); [s.assertGreater(G.parse(o)[0], 0) for o in G.sentences(e['gloss'])]
if __name__ == '__main__': unittest.main()
