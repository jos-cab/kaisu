"""Compares the official dictionary in Notion with the copy in dictionary/. Nothing changes unless you ask for it with an approved decision.
  1. In Notion, open the Dictionary database, then ••• > Export > CSV.
  2. python3 tools/sync_dictionary.py export.csv                            shows the differences and ends with 1 if there are any
  3. python3 tools/sync_dictionary.py export.csv --apply --decision CLD-NN   brings them into dictionary/*.csv
--apply copies meanings, definitions, class, frame, field and relations of existing entries. It never changes the form of a word, and it never adds or removes one: it lists them, because a new root also needs
an example gloss and a Spanish definition, which Notion does not hold. After applying: python3 tools/build_dictionary.py, python3 tools/build_docs.py, python3 tests/run.py, and a line in CHANGELOG.md."""
import argparse, csv, os, re, sys
RA = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, RA); sys.dont_write_bytecode = True
from kaisu import text
CLASS = dict(T='Thing', E='Event', Q='Quality', P='Link word', K='Quantity or pointer', N='Number', A='Adverb', D='Circumstance', I='Interjection', C='Joining word', M='Mark', O='Builder', W='Question word', X='Negation'); CODE = {v: k for k, v in CLASS.items()}
NEED = ['Word', 'Gloss', 'Spanish', 'Class', 'Definition', 'Frame', 'Example', 'Related', 'Parts', 'Field', 'Uses per million']
def rows(f): return list(csv.DictReader(open(f'{RA}/dictionary/{f}', encoding='utf8')))
def official(compounds=False):
    """the local dictionary, written as Notion shows it"""
    if compounds: return {r['id']: {'Word': r['form'], 'Gloss': r['gloss_en'], 'Spanish': r['gloss_es'], 'Class': CLASS[r['class']], 'Parts': r['id'], 'Definition': r['definition_en']} for r in rows('compounds.csv')}
    return {r['id']: {'Word': r['form'], 'Gloss': r['id'], 'Spanish': r['gloss_es'], 'Class': CLASS[r['class']], 'Definition': r['definition_en'], 'Frame': r['frame'], 'Example': f"{text.write(r['example_gloss'])} — {r['example_en']}", 'Related': r['related'], 'Field': r['field'], 'Uses per million': str(round(float(r['per_million'])))} for r in rows('roots.csv')}
def clean(x): return re.sub(r'\s+', ' ', (x or '').replace('\u00a0', ' ')).strip()
def compare(path):
    N = list(csv.DictReader(open(path, encoding='utf-8-sig'))); miss = [c for c in NEED if c not in (N[0] if N else {})]
    if miss: raise SystemExit('the export lacks these columns: ' + ', '.join(miss))
    out = []
    for comp, mine in ((False, official()), (True, official(True))):
        theirs = {}
        for r in N:
            if bool(clean(r['Parts'])) != comp: continue
            k = clean(r['Parts' if comp else 'Gloss'])
            if k in theirs: raise SystemExit(f'twice in Notion: {k}')
            theirs[k] = r
        for k in sorted(set(theirs) - set(mine)): out.append((comp, k, 'only in Notion', '', clean(theirs[k]['Word'])))
        for k in sorted(set(mine) - set(theirs)): out.append((comp, k, 'only here', mine[k]['Word'], ''))
        for k in mine:
            if k in theirs:
                for c, v in mine[k].items():
                    w = clean(theirs[k][c]); w = w.replace(',', '').split('.')[0] if c == 'Uses per million' else w
                    if w != clean(v): out.append((comp, k, c, clean(v), w))
    return out, len(N)
FIELDS = {'Spanish': 'gloss_es', 'Definition': 'definition_en', 'Class': 'class', 'Frame': 'frame', 'Field': 'field', 'Related': 'related'}
def apply(D):
    left = []
    for comp, f in ((False, 'roots.csv'), (True, 'compounds.csv')):
        R = rows(f); by = {r['id']: r for r in R}; n = 0
        for c, k, what, _, new in D:
            if c != comp: continue
            col = 'gloss_en' if comp and what == 'Gloss' else FIELDS.get(what)
            if not col: left.append((k, what)); continue
            by[k][col] = CODE[new] if what == 'Class' else new; n += 1
        if n:
            with open(f'{RA}/dictionary/{f}', 'w', encoding='utf8', newline='') as o: w = csv.DictWriter(o, R[0].keys(), lineterminator='\n'); w.writeheader(); w.writerows(R)
        print(f'{f}: {n} change(s) applied')
    for k, what in left: print(f'NOT applied, do it by hand: {k}: {what}')
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('export'); p.add_argument('--apply', action='store_true'); p.add_argument('--decision'); a = p.parse_args()
    if a.apply and not re.fullmatch(r'CLD-\d+', a.decision or ''): raise SystemExit('--apply needs --decision CLD-n: no change enters the official version without an approved decision')
    D, n = compare(a.export); print(f'{n} entries in Notion, {len(D)} difference(s)')
    for c, k, what, old, new in D: print(f"  {'compound' if c else 'root'} {k} · {what}: «{old}» here, «{new}» in Notion")
    if a.apply and D: apply(D); print(f'Now write the change in CHANGELOG.md with {a.decision}, rebuild and run the tests.'); return 0
    return 1 if D else 0
if __name__ == '__main__': sys.exit(main())
