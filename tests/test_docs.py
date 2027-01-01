"""Every example of the documentation and of the manual is checked against the grammar, and the generated pages are up to date."""
import os, re, sys, unittest
from common import RA
sys.path.insert(0, RA + '/tools'); import build_docs as B, build_dictionary as D
class Docs(unittest.TestCase):
    def test_up_to_date(s):
        for p, t in B.build(): s.assertEqual(open(f'{RA}/{p}', encoding='utf8').read(), t, f'{p} is out of date: run tools/build_docs.py')
    def test_dictionary_json_up_to_date(s): s.assertEqual(open(RA + '/dictionary/dictionary.json', encoding='utf8').read(), D.build())
    def test_links(s):
        def anchors(t): return {re.sub(r'[^\w\- ]', '', re.sub(r'[*`]|\[([^\]]*)\]\([^)]*\)', r'\1', h).strip().lower()).replace(' ', '-') for h in re.findall(r'^#+ (.+)$', t, re.M)}
        for base, _, fs in os.walk(RA):
            if '/.git' in base or 'node_modules' in base: continue
            for f in fs:
                if not f.endswith('.md') or '/docs/source' in base or '/site/content' in base: continue        # those links are checked once built
                t = open(f'{base}/{f}', encoding='utf8').read(); body = re.sub(r'```.*?```', '', t, flags=re.S)
                for u in re.findall(r'\]\(([^)\s]+)\)', body):
                    if re.match(r'(https?|mailto):', u): continue
                    path, _, a = u.partition('#'); q = os.path.normpath(os.path.join(base, path)) if path else f'{base}/{f}'; s.assertTrue(os.path.exists(q), f'{f}: {u}')
                    if a: s.assertIn(a, anchors(open(q, encoding='utf8').read()), f'{f}: {u}')
    def test_both_languages_teach_the_same(s):
        g = lambda l, k: re.findall(r'\{\{[GTP]: (.*?)\s*\}\}', open(f'{RA}/docs/source/{l}/{k}.md', encoding='utf8').read()); s.assertEqual(g('es', 'gramatica'), g('en', 'grammar')); s.assertGreaterEqual(len(g('es', 'manual')), len(g('en', 'manual')))
    def test_phrases_by_level(s):
        r = B.rows('phrases'); s.assertEqual({x['level'] for x in r}, set('123456')); s.assertGreaterEqual(len(r), 75); s.assertGreaterEqual(len({x['dialogue'] for x in B.rows('dialogues')}), 4)
        for x in r: s.assertTrue(x['es'] and x['en'] and x['note_es'] and x['note_en'], x)
    def test_no_private_paths(s):
        for base, _, fs in os.walk(RA):
            if '/.git' in base or '__pycache__' in base: continue
            for f in fs:
                if f.endswith(('.ttf', '.woff2', '.png')): continue
                t = open(f'{base}/{f}', encoding='utf8', errors='ignore').read(); s.assertNotRegex(t, r'/home/(?!runner)[a-z]', f); s.assertNotIn('app.notion' + '.com', t, f)
if __name__ == '__main__': unittest.main()
