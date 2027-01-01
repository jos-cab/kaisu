"""Dictionary: complete, and consistent with the phonology, the grammar and the assignment rules (CLD-21, 25, 27, 33, 34)."""
import collections, re, unittest
from common import *; from kaisu import phonology as F, grammar as G, text; from kaisu.lexicon import roots, compounds, CLASSES, head
R, C = roots(), compounds(); FRAMES = set('tidcvwbmq')
class Dictionary(unittest.TestCase):
    def test_complete_fields(s):
        for r in R.values():
            for c in 'id form pronunciation syllables class field definition_en definition_es gloss_es example_gloss example_en example_es related per_million'.split(): s.assertTrue(r[c], (r['id'], c))
            s.assertIn(r['class'], CLASSES); s.assertTrue(set(r['frame']) <= FRAMES, r['id'])
            s.assertEqual(r['pronunciation'], F.ipa(r['form'])); s.assertEqual(int(r['syllables']), F.count_syllables(r['form']))
    def test_every_event_has_a_frame(s): s.assertFalse([r['id'] for r in R.values() if r['class'] == 'E' and not r['frame']])
    def test_valid_unique_forms(s):
        f = [r['form'] for r in R.values()]; s.assertEqual(len(f), len(set(f))); s.assertFalse(set(f) & set(F.GRID))
        for x in f: s.assertEqual(F.errors(x), [], x)
    def test_distinct_spanish_glosses(s):
        d = collections.Counter(r['gloss_es'] for r in R.values()); s.assertFalse([x for x, n in d.items() if n > 1])
    def test_distinct_definitions(s):
        d = collections.Counter(r['definition_en'] for r in R.values()); s.assertFalse([x for x, n in d.items() if n > 1])
    def test_relations_exist(s):
        for r in R.values():
            for x in r['related'].split(): s.assertIn(x[1:], R, r['id']); s.assertIn(x[0], '~!', r['id'])
    def test_opposites_both_ways(s):
        """if A gives B as its opposite, B names A"""
        mal = [(r['id'], x[1:]) for r in R.values() for x in r['related'].split() if x[0] == '!' and r['id'] not in [y[1:] for y in R[x[1:]]['related'].split()]]
        s.assertEqual(mal, [])
    def test_length_by_frequency(s):
        """CLD-21: the 340 most frequent roots have one syllable; the rest, two"""
        o = sorted(R.values(), key=lambda r: (-float(r['per_million']), r['id'])); s.assertEqual({r['syllables'] for r in o[:340]}, {'1'}); s.assertEqual({r['syllables'] for r in o[340:]}, {'2'})
    def test_hard_distance_rule(s):
        """CLD-33: no pair of the same field, related or grammatical, differs only by weak contrasts"""
        gram = {'relation', 'link', 'quantity', 'pointer'}; fam = lambda r: 'gram' if r['field'] in gram else r['field']; k = collections.defaultdict(list)
        for r in R.values(): k[F.weak_key(r['form'])].append(r)
        rel = {frozenset((r['id'], x[1:])) for r in R.values() for x in r['related'].split()}
        for v in k.values():
            for i, a in enumerate(v):
                for b in v[i + 1:]:
                    s.assertNotEqual(a['syllables'], '2', (a['id'], b['id'])); s.assertNotEqual(fam(a), fam(b), (a['id'], b['id'])); s.assertNotIn(frozenset((a['id'], b['id'])), rel)
        for g in F.GRID:
            for r in k.get(F.weak_key(g), []): s.assertNotEqual(fam(r), 'gram', (g, r['id']))
    def test_s_is_never_the_only_difference(s):
        """CLD-7: neither between equal lengths, nor when it is removed"""
        f = {r['form'] for r in R.values()} | set(F.GRID)
        for x in f:
            if 's' in x: s.assertNotIn(x.replace('s', ''), f, x)
    def test_fixed_forms(s):
        """an assigned form never moves: the forms of version 1.0 are all still there"""
        for l in open(RA + '/tests/forms-1.0.tsv', encoding='utf8'): i, f = l.split(); s.assertEqual(R[i]['form'], f, i)
    def test_examples(s):
        """each example uses its root, the grammar accepts it and all its words exist"""
        for i, r in R.items():
            g = r['example_gloss']; s.assertTrue(any(i in t.split('-') for t in g.split()) or i in g.split(), i); text.write(g)
            for o in G.sentences(g): s.assertTrue(G.parse(o)[0], (i, g))
    def test_compounds(s):
        f = collections.Counter(c['form'] for c in C.values()); s.assertEqual(max(f.values()), 1)
        for i, c in C.items():
            p = i.split('-'); s.assertGreater(len(p), 1); s.assertTrue(all(u in R for u in p), i); s.assertTrue(c['gloss_es'] and c['gloss_en'], i)
            s.assertEqual(c['form'], '-'.join(R[u]['form'] for u in p)); s.assertEqual(c['class'], R[head(i)]['class'], i); s.assertNotIn(i, R)
    def test_pronunciation_of_compounds(s):
        """every source shows the parts of a compound apart, each one as the dictionary says it"""
        import json
        from kaisu import text
        R, C = roots(), compounds(); W = {w['id']: w for w in json.load(open(RA + '/dictionary/dictionary.json', encoding='utf8'))['words']}
        for i, c in C.items():
            p = ' '.join(R[u]['pronunciation'].strip('/') for u in i.split('-')); s.assertEqual(W[i]['pronunciation'], f'/{p}/', i); s.assertEqual(text.pronounce(i), p, i)
            s.assertEqual(len(re.split(r'[ .]', p)), int(c['syllables']), i)
    def test_meaning_history(s):
        """what a reviewed meaning said before is kept, and what it says now is what the dictionary says"""
        C = compounds(); H = read_csv('dictionary/meaning-history.csv'); last = {h['compound']: h for h in H}; s.assertEqual((len(H), len(last)), (8, 7)); s.assertEqual(len({(h['compound'], h['version']) for h in H}), len(H)); seen = {}
        for h in H:
            c = C[h['compound']]; s.assertEqual(h['form'], c['form']); b = seen.get(h['compound']); seen[h['compound']] = h
            if b: s.assertEqual((h['es_before'], h['en_before']), (b['es_after'], b['en_after']), 'each review starts where the earlier one ended')
            if h is last[h['compound']]: s.assertEqual((h['es_after'], h['en_after']), (c['gloss_es'], c['gloss_en']))
            s.assertRegex(h['decision'], r'^CLD-\d+$'); s.assertTrue(h['reason_es'] and h['reason_en'] and h['es_before'] and h['en_before'])
            s.assertIn(h['result'], ('corrected', 'kept', 'pending', 'decided')); s.assertEqual((h['es_before'], h['en_before']) != (h['es_after'], h['en_after']), h['result'] in ('corrected', 'decided'), h)
        s.assertEqual([i for i, h in last.items() if h['result'] == 'pending'], [])
    def test_scope_of_a_compound(s):
        """a compound has a definition only where a decision fixed its scope, and then in both languages and in every copy (CLD-47)"""
        import json
        W = {w['id']: w for w in json.load(open(RA + '/dictionary/dictionary.json', encoding='utf8'))['words']}; D = {i: c for i, c in compounds().items() if c['definition_en'] or c['definition_es']}; s.assertEqual(list(D), ['speak-machine'])
        for i, c in D.items(): s.assertEqual(W[i]['definition'], dict(en=c['definition_en'], es=c['definition_es'])); s.assertTrue(c['definition_en'].endswith('.') and c['definition_es'].endswith('.'))
        s.assertIn('by phone', R['call']['definition_en']); s.assertNotIn('teléfono', C['speak-machine']['gloss_es'])
    def test_history(s):
        """every earlier form is in the history with its replacement, made of current roots"""
        H = read_csv('dictionary/history.csv'); n = collections.Counter(h['origin'] for h in H); s.assertEqual(sorted(n.values()), [8, 47, 188, 1188]); s.assertFalse([h for h in H if not h['gloss_1_0']])
        for h in H:
            if h['form_1_0']:
                for p in h['form_1_0'].replace('-', ' ').split(): p[0].isupper() or s.assertEqual(F.errors(p), [], h)
if __name__ == '__main__': unittest.main()
