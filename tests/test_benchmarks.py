"""The comparison with other languages repeats exactly, and what was frozen before translating has not changed."""
import csv, hashlib, json, os, shutil, subprocess, sys, tempfile, unittest
from common import RA
from kaisu import grammar as G, text
B = RA + '/benchmarks'
class Benchmarks(unittest.TestCase):
    def test_frozen_inputs(s):
        for l in open(B + '/FROZEN.txt'):
            h, f = l.split()
            if not f.startswith('language-1.0/'): s.assertEqual(hashlib.sha256(open(f'{B}/{f}', 'rb').read()).hexdigest(), h, f)
    def test_every_kaisu_sentence_is_grammatical(s):
        R = list(csv.DictReader(open(B + '/corpus/parallel.tsv', encoding='utf8'), delimiter='\t', quoting=csv.QUOTE_NONE)); s.assertEqual(len(R), 218)
        for r in R: s.assertTrue(all(G.parse(x)[0] for x in G.sentences(r['gloss'])), r['id']); s.assertEqual(text.write(r['gloss']), r['kaisu'], r['id']); s.assertTrue(all(r[l].strip() for l in ('en', 'es', 'zh', 'tr', 'vi', 'eo')), r['id'])
    def test_results_repeat(s):
        with tempfile.TemporaryDirectory() as d:
            shutil.copytree(RA + '/benchmarks', d + '/benchmarks'); shutil.copytree(RA + '/kaisu', d + '/kaisu'); shutil.copytree(RA + '/dictionary', d + '/dictionary'); shutil.copy(RA + '/VERSION', d)
            for f in ('measure', 'explain'): subprocess.run([sys.executable, '-B', f'{d}/benchmarks/scripts/{f}.py'], check=True, capture_output=True, timeout=280)
            for f in ('tables.md', 'summary.json', 'per-item.csv', 'causes.md', 'causes.json'): s.assertEqual(open(f'{d}/benchmarks/results/{f}', encoding='utf8').read(), open(f'{B}/results/{f}', encoding='utf8').read(), f)
if __name__ == '__main__': unittest.main()
