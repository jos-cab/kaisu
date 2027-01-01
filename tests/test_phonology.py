"""Inventory, syllable, word and boundaries (CLD-19, CLD-20, CLD-33)."""
import itertools, random, unittest
from common import *; from kaisu import phonology as F; from kaisu.lexicon import roots
class Phonology(unittest.TestCase):
    def test_inventory(s):
        s.assertEqual(len(F.INITIALS), 13); s.assertEqual(len(F.SYLLABLES), 447); s.assertEqual(len(F.RIMES), 26); s.assertEqual(len(F.syllables()), len(F.SYLLABLES))
        s.assertEqual(len(F.GRID), 30); s.assertTrue(set(F.GRID) <= F.SYLLABLES)
    def test_valid_words(s):
        for w in 'mi je lansal lasansan twan pjau koin'.split(): s.assertEqual(F.errors(w), [], w)
    def test_invalid_words(s):
        for w in ['', 'sa', 'ji', 'wu', 'an', 'kat', 'pla', 'kain' + 'l', 'taik', 'tja', 'pwa', 'kasasasa', 'kana', 'fa', 'ña', 'tasn', 'hji']: s.assertTrue(F.errors(w), w)
    def test_parts_rebuild(s):
        for x in F.SYLLABLES: s.assertEqual(''.join(F.parts(x)), x)
    def test_every_pair_of_syllables_splits(s):
        """unambiguous boundaries: the 447 × 447 pairs of joined syllables split again in the same place"""
        for a, b in itertools.product(sorted(F.SYLLABLES), repeat=2): s.assertEqual(F.split_words(a + b), [a, b])
    def test_random_strings(s):
        V = [r['form'] for r in roots().values()] + F.GRID; r = random.Random(3)
        for _ in range(20000): w = r.choices(V, k=r.randint(2, 9)); s.assertEqual(F.split_words(''.join(w)), w)
    def test_only_one_partition(s):
        """with the dictionary, a string allows no other division into words, even when all are tried"""
        V = {r['form'] for r in roots().values()} | set(F.GRID); r = random.Random(5); L = sorted(V); m = max(map(len, V))
        def cuantas(c):
            n = [1] + [0] * len(c)
            for j in range(1, len(c) + 1): n[j] = sum(n[i] for i in range(max(0, j - m), j) if c[i:j] in V)
            return n[-1]
        for _ in range(4000): s.assertEqual(cuantas(''.join(r.choices(L, k=6))), 1)
    def test_s_never_begins_a_word(s):
        s.assertFalse([r for r in roots().values() if r['form'][0] == 's'])
    def test_merged(s): s.assertEqual(F.merged('wan', 'noi'), 'wanoi'); s.assertIsNone(F.merged('wan', 'loi'))
    def test_ipa(s): s.assertEqual(F.ipa('cai'), '/t͡ʃai̯/'); s.assertEqual(F.ipa('lansal'), '/lan.sal/')
if __name__ == '__main__': unittest.main()
