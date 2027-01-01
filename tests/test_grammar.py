"""Grammar: order, person and tense, negation, questions, arguments, cause, relatives, ambiguity (CLD-22 to 26, 30 to 32, 36)."""
import unittest
from common import *; from kaisu.grammar import parse, sentences, GlossError; from kaisu.lexicon import roots
def n(g):
    r = []
    for o in sentences(g):
        try: r.append(parse(o)[0])
        except GlossError: return 0
    return min(r) if r else 0
def lectura(g): return str(parse(sentences(g)[0])[1])
class Grammar(unittest.TestCase):
    def si(s, *g): [s.assertGreater(n(x), 0, x) for x in g]
    def no(s, *g): [s.assertEqual(n(x), 0, x) for x in g]
    def test_fixed_order(s):
        """subject, event, object; no other order"""
        s.si('MI see dog .', 'dog see MO .', 'man LI see dog .'); s.no('MI dog eat .', 'eat MI dog .', 'dog MI eat .', 'eat dog MI .', 'LI man eat dog .', 'man dog LI eat rice and .')
    def test_one_reading_for_every_transitive(s):
        for r in roots().values():
            if r['class'] == 'E' and 't' in r['frame']: s.assertEqual(n(f"MI {r['id']} LO ."), 1, r['id']); s.assertGreater(n(f"=Ana {r['id']} thing this ."), 0, r['id'])
    def test_person_and_tense(s):
        for p in 'MTLDG':
            for t in 'IAUE': s.si(f'{p}{t} eat .', f'{p}{t} no eat .')
        s.no('MO LI eat .', 'MO LA eat .', 'MI LI eat .', 'eat MI .', 'see MI .'); s.si('dog see MO .', 'house MO LI big .')
    def test_li(s):
        """li is left out only with a simple subject before an event"""
        s.si('dog eat .', 'dog big eat .', 'dog and cat eat .', 'dog always eat .', 'dog LI big .'); s.assertIn('fragmento', lectura('dog big .')); s.assertIn('ninguno', lectura('dog no eat .')); s.no('dog CI big eat .', 'dog of =Ana and me eat .', 'dog with cat eat .'); s.assertIn('fragmento', lectura('dog at house .'))
    def test_negation(s):
        s.si('MI no eat .', 'dog LA no eat .', 'person no LA arrive .', 'MI see thing no .', 'MI want no go .', 'no go !'); s.no('MI eat no .', 'no MI eat .'); s.assertNotEqual(lectura('MI no want go .'), lectura('MI want no go .'))
    def test_questions(s):
        """a yes or no question takes its word at the end; the others, their word in its place"""
        s.si('TI eat q ?', 'TI see who ?', 'who LA arrive ?', 'where TI go ?', 'TI want water or food q ?'); s.no('q TI eat ?', 'TI q eat ?', 'TI eat ?', 'TI want water or food ?', 'TI good , yes ?'); s.assertIn('pregunta', lectura('TI eat q ?')); s.assertNotIn('pregunta', lectura('TI eat .'))
    def test_arguments(s):
        """each event allows only what its frame says"""
        s.si('MI give LO book .', 'MI give book to friend MO .', 'MI sleep .', 'MI want go .', 'MI know TI good .'); s.no('MI sleep LO book .', 'MI eat LO book .', 'MI eat TI good .')
    def test_unmarked_cause(s):
        s.si('MI burn paper .', 'paper burn .', 'MI clean hand .', 'MI make LO go .', 'MI make house LI clean .'); s.assertEqual(n('MI burn paper .'), 1); s.assertEqual(n('paper burn .'), 1)
    def test_relatives(s):
        s.si('book CO MA read LI good .', 'person CI run LI friend MO .', 'MI see person CI run .', 'house CO MI live at LI old .')
        s.no('book MA read LI good .', 'person run LI friend MO .')
    def test_closing(s):
        """the comma and the closing word do the same"""
        for a in ('book CO MA read , LI good .', 'MI see person with glass-see , at house .'): s.assertEqual(n(a), n(a.replace(',', 'closer'))); s.si(a)
    def test_attachment_to_the_last_open(s):
        s.assertNotEqual(lectura('MI know TI come because LI good .'), lectura('MI know TI come , because LI good .'))
    def test_modifiers_follow(s): s.si('house big LI old .', 'house MO LI old .', 'house this three LI old .'); s.no('big house LI old .', 'this house LI old .', 'MO house LI old .', 'three house LI old .')
    def test_names(s): s.si('name_mark =Ana LI word .', 'name_mark =Ana =Maria closer LI person-heal .', 'name MO LI name_mark =Ana .')
    def test_unknown_words(s): s.no('MI see blorp .', 'MI CAUS go .', 'PLACE: house MI eat .', '{ MI eat } .')
    def test_coverage(s):
        for l in open(RA + '/tests/corpus/coverage.tsv', encoding='utf8'):
            if l[0] == '#': continue
            k, g = l.split('\t')[:2]
            with s.subTest(g=g): (s.no if k == 'X' else s.si)(g)
    def test_corpus(s):
        for f, i, g in corpus('regression', 'blind', 'previous24'):
            with s.subTest(f=f, i=i): s.si(g)
    def test_ambiguity_does_not_grow(s):
        """regression: at least two thirds of the units have a single structure, and the median is one"""
        L = sorted(parse(o)[0] for _, _, g in corpus('regression', 'blind') for o in sentences(g)); s.assertEqual(L[len(L) // 2], 1); s.assertGreater(sum(x == 1 for x in L) / len(L), 2 / 3)
if __name__ == '__main__': unittest.main()
