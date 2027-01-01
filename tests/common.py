import csv, os, sys
sys.dont_write_bytecode = True
RA = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, RA)
def corpus(*files):
    """(file, id or type, gloss)"""
    for f in files:
        for l in open(f'{RA}/tests/corpus/{f}.tsv', encoding='utf8'):
            if l.strip() and l[0] != '#': c = l.rstrip('\n').split('\t'); yield f, c[0], c[1]
def read_csv(r): return list(csv.DictReader(open(f'{RA}/{r}', encoding='utf8')))
ALL = ('regression', 'blind', 'coverage', 'previous24')
