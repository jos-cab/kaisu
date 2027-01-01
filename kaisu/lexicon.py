"""Official dictionary: roots and fixed compounds. Reads dictionary/roots.csv and dictionary/compounds.csv."""
import csv, os, functools
RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
CLASSES = {'T': 'thing', 'E': 'event', 'Q': 'quality', 'N': 'number', 'D': 'circumstance', 'A': 'adverb', 'P': 'link word', 'C': 'joining word',
          'K': 'quantity or pointer', 'W': 'question word', 'I': 'interjection', 'O': 'builder', 'M': 'mark', 'X': 'negation'}

def _lee(n):
    with open(os.path.join(RAIZ, 'dictionary', n), encoding='utf8') as f: return list(csv.DictReader(f))

@functools.lru_cache(None)
def roots(): return {r['id']: r for r in _lee('roots.csv')}

@functools.lru_cache(None)
def compounds(): return {r['id']: r for r in _lee('compounds.csv')}

@functools.lru_cache(None)
def by_form(): return {r['form']: r for r in roots().values()}

def head(u):
    """The part that gives a compound its class: the first, except with opp- (the opposite of), where it is the second."""
    p = u.split('-'); return p[1] if p[0] == 'opp' and len(p) > 1 else p[0]
