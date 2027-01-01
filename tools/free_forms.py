"""Lists free forms for a new root, without moving any existing one (CLD-33, CLD-34).
  python3 tools/free_forms.py --field object [--near table,seat] [--syllables 2] [--n 15]
Every form shown obeys the hard rules. They are ordered by distance to the roots of the same field and to those given with --near: a weak contrast (p/t/k, b/d/g, m/n, i/e, o/u) counts a third of a full one.
The order is a help, not a proof. The 623 official forms were chosen with a fuller method, based on published data of sound confusion.
Before adding a root read docs/en/dictionary.md: a compound or a phrase is usually enough."""
import argparse, os, sys
RA = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, RA); sys.dont_write_bytecode = True
from kaisu.lexicon import roots
from kaisu.phonology import SYLLABLES, GRID, WEAK_CONTRASTS, weak_key, rimes, count_syllables, errors, parts
AVOID = set('kak pik kuk kok kon con cul kul dik nik cok puk guk hoi'.split())     # offensive in widely spoken languages
GRAMMATICAL = {'relation', 'link', 'quantity', 'pointer'}
def units(w):
    o = []
    for k, s in enumerate(w.split('s')):
        if k: o += ['s'] + list(parts('h' + s))[2:]
        else: o += list(parts(s))
    return o
def weak(a, b): return any(a in g and b in g for g in WEAK_CONTRASTS if a and b and len(a) == len(b) == 1)
def distance(a, b): x, y = units(a), units(b); return sum(0 if p == q else 1 / 3 if weak(p, q) else 1 for p, q in zip(x, y)) + abs(len(x) - len(y))
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('--field', required=True); p.add_argument('--near', default=''); p.add_argument('--syllables', type=int, default=2, choices=(1, 2)); p.add_argument('--n', type=int, default=15); a = p.parse_args()
    R = roots(); near = {x for x in a.near.split(',') if x}; fields = sorted({r['field'] for r in R.values()})
    if near - set(R): raise SystemExit(f'not roots: {", ".join(sorted(near - set(R)))}')
    if a.field not in fields: raise SystemExit('fields: ' + ', '.join(fields))
    fam = lambda c: 'grammatical' if c in GRAMMATICAL else c; used = {r['form'] for r in R.values()} | set(GRID); no_s = {u.replace('s', '') for u in used}
    hard = {weak_key(r['form']) for r in R.values() if count_syllables(r['form']) == 2 or fam(r['field']) == fam(a.field) or r['id'] in near} | ({weak_key(g) for g in GRID} if fam(a.field) == 'grammatical' else set())
    first = sorted(SYLLABLES - AVOID - set(GRID)); S = first if a.syllables == 1 else [x + 's' + r for x in first for r in rimes() if r not in AVOID]
    S = [x for x in S if x not in used and weak_key(x) not in hard and x not in no_s and x.replace('s', '') not in used]; assert not any(map(errors, S))
    V = [r['form'] for r in R.values() if (r['field'] == a.field or r['id'] in near) and count_syllables(r['form']) == a.syllables]
    for d, s, x in sorted(((min((distance(x, v) for v in V), default=9), sum(1 for v in V if distance(x, v) < 1.5), x) for x in S), key=lambda t: (-t[0], t[1], len(t[2]), t[2]))[:a.n]: print(f'{x:10s} distance to the closest: {d:.2f}   close ones: {s}')
    print(f'{len(S)} free forms of {a.syllables} syllable(s) obey the rules')
if __name__ == '__main__': main()
