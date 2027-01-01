"""Names (CLD-28, 32) and numbers (CLD-15, 35)."""
import random, unittest
from common import *; from kaisu import names as N, numbers as U, phonology as F, text
class Names(unittest.TestCase):
    L = read_csv('tests/names112.csv')
    def test_valid(s):
        for r in s.L:
            f = N.adapt(r['ipa']); S = F.syllabify(f); s.assertTrue(all(x in F.SYLLABLES or x[0] == 's' and x[1:] in F.RIMES for x in S), (r['name'], f)); s.assertNotEqual(f[0], 's')
    def test_one_syllable_per_vowel(s):
        """no vowels are added: never more syllables than vowels (or one if there is none)"""
        for r in s.L: v = sum(x in N.VOCAL for x in N.sonidos(r['ipa'])); s.assertLessEqual(F.count_syllables(N.adapt(r['ipa'])), max(1, v), r['name'])
    def test_distinct(s): s.assertGreaterEqual(len({N.adapt(r['ipa']) for r in s.L}), 109)
    def test_never_contain_the_closing_word(s):
        cierre = text.word('closer'); r = random.Random(2); A = list(N.CLASE) + list(N.VOCAL) * 2
        for x in [r_['ipa'] for r_ in s.L] + [''.join(r.choices(A, k=r.randint(2, 9))) for _ in range(20000)] + ['lwise', 'wise', 'luise', 'awiseta']: s.assertNotIn(cierre, F.split_words(N.adapt(x)), x)
    def test_heard_whole(s):
        """mark + name + closing word, said without pauses, returns the name even if it sounds like words of the language"""
        for r in s.L:
            f = N.adapt(r['ipa']).capitalize(); g = f'name_mark =={f} closer LI person-heal .'; c = ''.join(w for w, _ in text.spoken_words(g)); s.assertEqual(text.hear(c), f'name_mark =={f} closer LI person heal')
    def test_acronyms(s): s.assertEqual(N.acronym('UNO'), 'huneho'); s.assertEqual(len(F.syllabify(N.acronym('DNA'))), 3)
class Numbers(unittest.TestCase):
    def test_round_trip(s):
        r = random.Random(1)
        for n in list(range(0, 3000)) + [r.randrange(10 ** 9) for _ in range(5000)]: s.assertEqual(U.read(U.say(n)), n)
    def test_examples(s): s.assertEqual(U.say(1906), 'thousand nine hundred six'.split()); s.assertEqual(U.say(25), 'two ten five'.split()); s.assertEqual(U.say('3.14'), 'three point one four'.split())
    def test_rejects(s):
        for x in ('one hundred', 'five two ten', 'ten hundred', 'six hundred thousand nine ten two hundred'):
            with s.assertRaises(ValueError): U.read(x.split())
if __name__ == '__main__': unittest.main()
