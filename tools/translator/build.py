#!/usr/bin/env python3
"""Collect everything the translator needs in one file: data.json. Standard library only.
Spanish equivalents come from the official dictionary; lexicon-es.txt only adds everyday synonyms. Every gloss is checked against the dictionary."""
import csv, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); R0 = os.path.normpath(H + '/../..'); sys.path.insert(0, R0); sys.dont_write_bytecode = True
from kaisu import lexicon as L, text
rd = lambda f: list(csv.DictReader(open(f'{R0}/dictionary/{f}', encoding='utf8')))
SKIP = {'interpretar', 'presentar', 'multitud', 'clase'}  # words whose usual sense is not the one of the entry
def known(g):
    for t in g.split():
        for u in t.split('-'):
            if not (u[0] == '=' or u in L.roots() or u == 'CI'): return False                  # CI: «that», a description with a link phrase
    return True
def build():
    roots, comps = rd('roots.csv'), rd('compounds.csv'); es = []; seen = set()
    def put(w, k, g, src):
        w = re.sub(r'\s*\(.*?\)', '', w).strip().lower()
        if w and w not in SKIP and (w, k, g) not in seen and not w.startswith('-') and '¿' not in w: seen.add((w, k, g)); es.append([w, k, g, src])
    kind = lambda w, c: 'v' if c == 'E' and re.search(r'([aei]r|ír)(se)?( |$)', w.split(' (')[0]) else 'a' if c == 'Q' else 'n'
    for n, l in enumerate(open(H + '/src/lexicon-es.txt', encoding='utf8'), 1):
        if l.strip() and l[0] != '#':
            w, k, g = l.rstrip('\n').split('|'); assert known(g), f'lexicon-es.txt {n}: {g}'; put(w, k, g, 'extra')
    for r in roots:
        if r['class'] in 'TEQ':
            for w in re.split(r'[,;] ', r['gloss_es']): put(w, kind(w, r['class']), r['id'], 'root')
    for c in comps:
        h = c['class']
        for w in re.split(r'[,;] ', c['gloss_es']): put(w, 'a' if h == 'Q' else kind(w, h), c['id'], 'compound')
    for h in rd('history.csv'):
        if h['origin'].startswith('prototipo') and h['gloss_1_0'] and known(h['gloss_1_0']) and h['earlier_name'] != h['gloss_1_0'] and ' ' not in h['gloss_1_0'] and h['gloss_1_0'][0] != '=':
            c = L.roots()[L.head(h['gloss_1_0'])]['class']
            if c in 'TEQ':
                for w in h['earlier_definition'].split(', '): put(w, kind(w, c), h['gloss_1_0'], 'retired')
    rel = lambda r: [x for x in r['related'].split() if x]
    return dict(version=open(R0 + '/VERSION').read().strip() if os.path.exists(R0 + '/VERSION') else '1.0',
        roots=[{'id': r['id'], 'form': r['form'], 'ipa': r['pronunciation'], 'class': r['class'], 'frame': r['frame'], 'field': r['field'], 'es': r['gloss_es'], 'def': r['definition_es'], 'def_en': r['definition_en'], 'ex': text.write(r['example_gloss']), 'exg': r['example_gloss'], 'exes': r['example_es'], 'rel': rel(r)} for r in roots],
        meanings={h['compound']: [h['result'], h['decision'], h['version'], h['es_before']] for h in rd('meaning-history.csv') if h['result'] != 'kept'},
        compounds=[{'id': c['id'], 'form': c['form'], 'class': c['class'], 'es': c['gloss_es'], 'en': c['gloss_en'], **({'def': c['definition_es'], 'def_en': c['definition_en']} if c['definition_es'] else {})} for c in comps], spanish=es)
def page(d):
    """one HTML file with everything inside: program, dictionary, rules and font"""
    import base64
    src = lambda n: open(f'{H}/src/{n}', encoding='utf8').read(); safe = lambda x: x.replace('</', '<\\/')
    js = '\n'.join(f'/* {n} */\n' + src(n) for n in ('names.js', 'spanish.js', 'grammar.js', 'to-kaisu.js', 'to-spanish.js', 'confirm.js', 'semantics.js', 'engine.js'))
    rules = json.load(open(R0 + '/rules/rules.json', encoding='utf8')); dump = lambda x: safe(json.dumps(x, ensure_ascii=False, separators=(',', ':')))
    font = base64.b64encode(open(R0 + '/script-assets/font/Columna-Regular.woff2', 'rb').read()).decode(); h = src('app.html')
    for k, v in {'/*FONT*/': font, '/*SCRIPTS*/': safe(js), '/*DATA*/null': dump(d), '/*RULES*/null': dump(rules), '/*UI*/': safe(src('ui.js'))}.items(): assert h.count(k) == 1, k; h = h.replace(k, v)
    return h
if __name__ == '__main__':
    d = build(); json.dump(d, open(H + '/data.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); h = page(d); open(H + '/kaisu.html', 'w', encoding='utf8').write(h)
    print(len(d['roots']), 'roots,', len(d['compounds']), 'compounds,', len(d['spanish']), 'Spanish entries; kaisu.html', len(h.encode()) // 1024, 'KiB')
