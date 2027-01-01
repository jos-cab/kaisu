#!/usr/bin/env python3
"""Parse the corpus with UDPipe 2 (LINDAT, Charles University) and store the CoNLL-U files in data/ud/. Sends only the public corpus sentences.
Needed once; the results are in the repository, so measuring does not need the network."""
import csv, json, os, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
B = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
MODELS = dict(en='english-ewt-ud-2.12-230717', es='spanish-ancora-ud-2.12-230717', zh='chinese-gsdsimp-ud-2.12-230717', tr='turkish-boun-ud-2.12-230717', vi='vietnamese-vtb-ud-2.12-230717')
URL = 'https://lindat.mff.cuni.cz/services/udpipe/api/process'
def parse(l):
    rows = list(csv.DictReader(open(B + '/corpus/parallel.tsv', encoding='utf8'), delimiter='\t', quoting=csv.QUOTE_NONE))
    data = urllib.parse.urlencode(dict(model=MODELS[l], tokenizer='presegmented', tagger='', parser='', data='\n'.join(r[l] for r in rows))).encode()
    with urllib.request.urlopen(urllib.request.Request(URL, data=data), timeout=100) as f: out = json.load(f)['result']
    blocks = [b for b in out.strip().split('\n\n') if b.strip()]
    assert len(blocks) == len(rows), (l, len(blocks), len(rows))
    os.makedirs(B + '/data/ud', exist_ok=True)
    with open(f'{B}/data/ud/{l}.conllu', 'w', encoding='utf8') as f:
        for r, b in zip(rows, blocks): f.write(f"# item = {r['id']}\n" + '\n'.join(x for x in b.split('\n') if not x.startswith('# ') or x.startswith('# text')) + '\n\n')
    return l, len(blocks)
with ThreadPoolExecutor(5) as ex: print(list(ex.map(parse, MODELS)))
