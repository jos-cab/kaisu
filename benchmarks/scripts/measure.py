#!/usr/bin/env python3
"""Measure the parallel corpus and write results/. Standard library only; takes a few seconds.
  measure.py            writes results/per-item.csv, summary.json, tables.md
Definitions: METHODOLOGY.md."""
import collections, csv, json, os, random, re, statistics as st, sys
from concurrent.futures import ProcessPoolExecutor
B = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, os.path.join(B, '..')); sys.dont_write_bytecode = True
from kaisu import grammar, lexicon, phonology
LANGS = ['kaisu', 'en', 'es', 'zh', 'tr', 'vi', 'eo']; OTHER = LANGS[1:]
NAME = dict(kaisu='Kaisu', en='English', es='Spanish', zh='Mandarin', tr='Turkish', vi='Vietnamese', eo='Esperanto')
METRICS = ['syllables', 'phonemes', 'chars', 'chars_nospace', 'words']
ROWS = list(csv.DictReader(open(B + '/corpus/parallel.tsv', encoding='utf8'), delimiter='\t', quoting=csv.QUOTE_NONE))
ITEM = {r['id']: r for r in ROWS}
def spoken():
    S = {l: collections.defaultdict(list) for l in LANGS}
    for l in OTHER:
        for r in csv.DictReader(open(f'{B}/data/spoken/{l}.tsv', encoding='utf8'), delimiter='\t', quoting=csv.QUOTE_NONE): S[l][r['item']].append((r['word'], int(r['syllables']), r['phonemes'].split()))
    for r in ROWS: S['kaisu'][r['id']] = [(w, phonology.count_syllables(w), list(w)) for w in r['kaisu_spoken'].split()]
    return S
SP = spoken()
def count(r, l):
    t = ' '.join(r[l].split()); w = SP[l][r['id']]
    return dict(syllables=sum(x[1] for x in w), phonemes=sum(len(x[2]) for x in w), chars=len(t), chars_nospace=len(t.replace(' ', '')), words=len(re.findall(r'[^\W_]+(?:[-\'][^\W_]+)*', t)) if l == 'kaisu' else len(w))
M = {r['id']: {l: count(r, l) for l in LANGS} for r in ROWS}
def ratio(ids, l, m): return sum(M[i]['kaisu'][m] for i in ids) / sum(M[i][l][m] for i in ids) - 1
def interval(ids, l, m, n=10000):
    rnd = random.Random(1); a = [M[i]['kaisu'][m] for i in ids]; b = [M[i][l][m] for i in ids]; k = range(len(ids)); d = []
    for _ in range(n): s = rnd.choices(k, k=len(ids)); d.append(sum(a[x] for x in s) / sum(b[x] for x in s) - 1)
    d.sort(); return [d[int(.025 * n)], d[int(.975 * n)]]
CI = {}
def prepare_intervals(groups):
    """the bootstrap intervals, spread over the processor's cores"""
    k = [(tuple(g), l, m) for g in groups for m in METRICS for l in OTHER]
    with ProcessPoolExecutor(min(8, os.cpu_count() or 1)) as ex: CI.update(zip(k, ex.map(interval, *zip(*k), chunksize=4)))
def compare(ids, ci=True):
    return {m: {l: dict(diff=ratio(ids, l, m), **(dict(ci=CI[tuple(ids), l, m]) if ci else {}), shorter=sum(M[i]['kaisu'][m] < M[i][l][m] for i in ids) / len(ids), equal=sum(M[i]['kaisu'][m] == M[i][l][m] for i in ids) / len(ids)) for l in OTHER} for m in METRICS}
def means(ids): return {m: {l: sum(M[i][l][m] for i in ids) / len(ids) for l in LANGS} for m in METRICS}
# ---------- C. grammatical words, agreement, distinctions left to context
FUNCTION = {'ADP', 'AUX', 'CCONJ', 'DET', 'PART', 'PRON', 'SCONJ'}
EO = set('la ne ĉu ke kaj sed aŭ se ĉar do kiam kvankam kvazaŭ ol mi vi li ŝi ĝi ni ili oni si min vin lin ŝin ĝin nin ilin sin mia via lia ŝia ĝia nia ilia sia al de en sur sub per por pro kun sen dum ĝis ekde je da pri kiel ĉe ĉirkaŭ inter kontraŭ krom post antaŭ tra trans el ekster malgraŭ anstataŭ laŭ preter estas estis estos estus tiu tio tiuj ĉiu ĉiuj ĉio iu iuj ia ies io kiu kiuj kio kia nenio neniu kiun kion kiujn tiun tion ĉion ĉi plu mem'.split())
def ud(l):
    o = collections.defaultdict(list); k = None; sent = []
    for x in open(f'{B}/data/ud/{l}.conllu', encoding='utf8'):
        x = x.rstrip('\n')
        if x.startswith('# item = '): k = x[9:]
        elif x and x[0] != '#':
            c = x.split('\t')
            if c[0].isdigit(): o[k].append(dict(id=int(c[0]), form=c[1], lemma=c[2].lower(), pos=c[3], feat=dict(f.split('=', 1) for f in c[5].split('|') if '=' in f), head=int(c[6]), rel=c[7]))
    return o
UD = {l: ud(l) for l in ('en', 'es', 'zh', 'tr', 'vi')}
GRID = {g.upper() for g in phonology.GRID}
def kaisu_units(r): return [u for t in r['gloss'].split() if t not in '.,?!:;()"' for u in (t.split('-') if t not in GRID else [t])]
def kaisu_function(u): return u in GRID or (u[0] != '=' and lexicon.roots()[u]['class'] in 'PCMOXKW')
def function_share():
    o = {}
    for l in OTHER:
        if l == 'eo':
            w = [x[0].lower() for r in ROWS for x in SP['eo'][r['id']]]; o[l] = (sum(x in EO for x in w), len(w))
        else:
            t = [x for r in ROWS for x in UD[l][r['id']] if x['pos'] not in ('PUNCT', 'SYM')]; o[l] = (sum(x['pos'] in FUNCTION for x in t), len(t))
    u = [x for r in ROWS for x in kaisu_units(r)]; o['kaisu'] = (sum(map(kaisu_function, u)), len(u)); return o
def agreement():
    """words whose form repeats a feature (person, number, gender, case) that another word of the sentence already shows"""
    o = {}
    for l in ('en', 'es', 'tr', 'zh', 'vi'):
        n = 0
        for r in ROWS:
            T = UD[l][r['id']]; by = {x['id']: x for x in T}
            for x in T:
                h = by.get(x['head']); subj = any(y['head'] == x['id'] and y['rel'].startswith('nsubj') for y in T); hs = h and any(y['head'] == h['id'] and y['rel'].startswith('nsubj') for y in T)
                if l == 'es':
                    if x['pos'] in ('DET', 'ADJ') and h and h['pos'] in ('NOUN', 'PROPN') and ('Gender' in x['feat'] or x['feat'].get('Number') == 'Plur'): n += 1
                    elif x['pos'] in ('ADJ', 'NOUN') and subj and 'Gender' in x['feat'] and x['pos'] == 'ADJ': n += 1
                    if x['feat'].get('VerbForm') == 'Fin' and (subj or x['rel'] in ('cop', 'aux', 'aux:pass') and hs): n += 1
                elif l == 'en':
                    if x['form'].lower() in ('these', 'those') and h and h['pos'] == 'NOUN': n += 1
                    if x['feat'].get('VerbForm') == 'Fin' and (x['feat'].get('Person') == '3' and x['feat'].get('Number') == 'Sing' and x['feat'].get('Tense') == 'Pres' or x['lemma'] == 'be') and (subj or x['rel'] in ('cop', 'aux', 'aux:pass') and hs): n += 1
                elif l == 'tr':
                    if x['pos'] in ('VERB', 'AUX') and x['feat'].get('Person') in ('1', '2') and (subj or hs): n += 1
                    if x['feat'].get('Person[psor]') and any(y['head'] == x['id'] and y['rel'] == 'nmod:poss' for y in T): n += 1
        o[l] = n
    o['eo'] = sum(bool(re.search(r'[^k]a(j|n|jn)$', x[0].lower())) and x[0].lower() not in ('kaj',) for r in ROWS for x in SP['eo'][r['id']])
    n = 0
    for r in ROWS:
        t = r['gloss'].split()
        for a, b in zip([None] + t, t):
            if b in ('LI', 'LA', 'LU', 'LE') and a is not None and a not in '.,?!:;()"' and (a not in GRID or a[-1] == 'O') and a.split('-')[0] in lexicon.roots() and lexicon.roots()[a.split('-')[0]]['class'] not in 'PCDAIM' or b in ('LI', 'LA', 'LU', 'LE') and a and (a[0] == '=' or a in ('MO', 'TO', 'LO', 'DO', 'GO')): n += 1
    o['kaisu'] = n; return o
def left_to_context():
    g = p = d = 0; G = {'he', 'she', 'him', 'her', 'his', 'hers', 'himself', 'herself'}
    for r in ROWS:
        T = UD['en'][r['id']]; u = set(kaisu_units(r)); g += any(x['form'].lower() in G for x in T) and not u & {'man', 'woman', 'male', 'female'}
        p += any(x['pos'] == 'NOUN' and x['feat'].get('Number') == 'Plur' for x in T) and not any(y in u for y in ('pl', 'all', 'some', 'much', 'few', 'most')) and not any(lexicon.roots().get(y, {}).get('class') == 'N' for y in u); d += any(x['lemma'] in ('the', 'a', 'an') and x['pos'] == 'DET' for x in T)
    return dict(gender_of_he_she=g, plural_of_a_noun=p, definite_or_indefinite_article=d)
# ---------- D. irregular forms
def english_regular(x):
    f, l, k = x['form'].lower(), x['lemma'], x['feat']; y = l[:-1] + 'i' if re.search('[^aeiou]y$', l) else l
    if k.get('Tense') == 'Past' or k.get('VerbForm') == 'Part' and k.get('Tense') == 'Past': return f in (y + 'ed', l + 'd' if l[-1] == 'e' else '', l + l[-1] + 'ed')
    if k.get('Person') == '3' and k.get('Number') == 'Sing' and k.get('Tense') == 'Pres': return f in (l + 's', y + 'es', l + 'es')
    if k.get('VerbForm') in ('Ger', 'Part'): return f in (l + 'ing', l[:-1] + 'ing', l + l[-1] + 'ing')
    return f == l or f in ("'ll",)
ES = {  # regular endings: mood-tense -> conjugation -> 1s 2s 3s 1p 2p 3p
 'Ind-Pres': dict(ar='o as a amos áis an', er='o es e emos éis en', ir='o es e imos ís en'), 'Ind-Past': dict(ar='é aste ó amos asteis aron', er='í iste ió imos isteis ieron', ir='í iste ió imos isteis ieron'),
 'Ind-Imp': dict(ar='aba abas aba ábamos abais aban', er='ía ías ía íamos íais ían', ir='ía ías ía íamos íais ían'), 'Ind-Fut': dict.fromkeys(('ar', 'er', 'ir'), '+é +ás +á +emos +éis +án'), 'Cnd-': dict.fromkeys(('ar', 'er', 'ir'), '+ía +ías +ía +íamos +íais +ían'), 'Cnd-Pres': dict.fromkeys(('ar', 'er', 'ir'), '+ía +ías +ía +íamos +íais +ían'),
 'Sub-Pres': dict(ar='e es e emos éis en', er='a as a amos áis an', ir='a as a amos áis an'), 'Sub-Imp': dict(ar='ara aras ara áramos arais aran', er='iera ieras iera iéramos ierais ieran', ir='iera ieras iera iéramos ierais ieran')}
def spanish_regular(x):
    f, l, k = x['form'].lower(), re.sub('se$', '', x['lemma']), x['feat']; c = l[-2:]; r = l[:-2]
    if c not in ('ar', 'er', 'ir'): return None
    v = k.get('VerbForm'); S = {r, re.sub('c$', 'qu', r) if c == 'ar' else r, re.sub('g$', 'gu', r) if c == 'ar' else r, re.sub('z$', 'c', r)}
    if v == 'Inf': return True
    if v == 'Ger': return f == r + ('ando' if c == 'ar' else 'iendo')
    if v == 'Part': return bool(re.fullmatch(re.escape(r) + ('ad' if c == 'ar' else 'id') + '[oa]s?', f))
    if k.get('Mood') == 'Imp': return any(f.startswith(s + e) for s in S for e in 'aeo')
    if not k.get('Mood'): return None
    forms = {f}; m = re.fullmatch(r'(.{2,}?)(me|te|se|lo|la|le|los|las|les|nos)', f)            # a pronoun written after the verb
    if m: forms.add(m[1].translate(str.maketrans('áéíóú', 'aeiou')))
    ends = {e for t in ES.values() for e in t[c].split()} | set('aei') | {'ad', 'ed', 'id'}; return any(g == (l + e[1:] if e[0] == '+' else s + e) for g in forms for s in S for e in ends)
def irregular():
    o = {}
    for l, f in (('en', english_regular), ('es', spanish_regular)):
        t = [(x, f(x)) for r in ROWS for x in UD[l][r['id']] if x['pos'] in ('VERB', 'AUX') and "'" not in x['form'] and x['form'] != 'not']; t = [(x, y) for x, y in t if y is not None]
        bad = [x for x, y in t if not y]; o[l] = dict(verbs=len(t), irregular=len(bad), share=len(bad) / len(t), different=len({(x['form'].lower()) for x in bad}))
    return o
def ambiguity():
    n = [grammar.parse(s)[0] for r in ROWS for s in grammar.sentences(r['gloss'])]; return dict(units=len(n), rejected=n.count(0), one=n.count(1) / len(n), three_or_less=sum(x <= 3 for x in n) / len(n), median=st.median(n), maximum=max(n))
# ---------- E. learning load
def load():
    o = {}
    for l in LANGS:
        w = collections.Counter(u for r in ROWS for u in kaisu_units(r) if u[0] != '=') if l == 'kaisu' else collections.Counter(x[0].lower() for r in ROWS for x in SP[l][r['id']])
        total = sum(w.values()); c = k = 0
        for _, q in w.most_common(): c += q; k += 1; 
        acc = k80 = 0
        for _, q in w.most_common():
            acc += q; k80 += 1
            if acc >= .8 * total: break
        lemmas = None if l in ('kaisu', 'eo') else len({(x['lemma'], x['pos']) for r in ROWS for x in UD[l][r['id']] if x['pos'] not in ('PUNCT', 'SYM')})
        signs = len({c for r in ROWS for c in r[l].lower() if c.isalpha() and (l != 'zh' or '一' <= c <= '鿿')}); o[l] = dict(different_words=len(w), words_for_80_percent=k80, lemmas=lemmas, different_letters_or_characters=signs, tokens=total)
    return o
def main():
    ids = [r['id'] for r in ROWS]; cats = list(dict.fromkeys(r['category'] for r in ROWS)); simple = [i for i in ids if ITEM[i]['category'] not in ('cause', 'compound', 'complex')]
    joined = [i for i in ids if ITEM[i]['category'] in ('cause', 'compound')]; complex_ = [i for i in ids if ITEM[i]['category'] == 'complex']; prepare_intervals([ids, simple, joined, complex_])
    S = dict(items=len(ids), categories={c: sum(r['category'] == c for r in ROWS) for c in cats}, totals={m: {l: sum(M[i][l][m] for i in ids) for l in LANGS} for m in METRICS}, means=means(ids), all=compare(ids),
             short=dict(items=len(simple), means=means(simple), **compare(simple)), joined=dict(items=len(joined), **compare(joined)), complex=dict(items=16, means=means(complex_), **compare(complex_)),
             by_category={c: compare([i for i in ids if ITEM[i]['category'] == c], ci=False) for c in cats}, category_means={c: means([i for i in ids if ITEM[i]['category'] == c]) for c in cats},
             column_script=dict(signs=sum(M[i]['kaisu']['syllables'] for i in ids), mandarin_characters=sum(len(re.findall('[一-鿿0-9０-９]', ITEM[i]['zh'])) for i in ids)),
             density_vs_english={m: {l: sum(M[i]['en'][m] for i in ids) / sum(M[i][l][m] for i in ids) for l in LANGS} for m in ('syllables', 'phonemes', 'chars')},
             function_words={l: dict(function=a, words=b, share=a / b) for l, (a, b) in function_share().items()}, agreement_marks=agreement(), left_to_context=left_to_context(), irregular_verbs=irregular(), kaisu_ambiguity=ambiguity(), learning_load=load())
    first = {x.split('\t')[0]: x.rstrip('\n').split('\t')[1] for x in open(B + '/corpus/kaisu-first-version-spoken.tsv', encoding='utf8')}; S['first_version_syllables'] = sum(phonology.count_syllables(w) for s in first.values() for w in s.split())
    os.makedirs(B + '/results', exist_ok=True); json.dump(S, open(B + '/results/summary.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    with open(B + '/results/per-item.csv', 'w', encoding='utf8', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['id', 'category'] + [f'{l}_{m}' for m in METRICS for l in LANGS]); w.writerows([[i, ITEM[i]['category']] + [M[i][l][m] for m in METRICS for l in LANGS] for i in ids])
    pct = lambda x: f'{x:+.1%}'.replace('-', '−'); T = ['# Result tables', '', f'Generated by `scripts/measure.py`. {len(ids)} meanings. A negative percentage means Kaisu is shorter.', '', '## Mean per expression', '', '| | ' + ' | '.join(NAME[l] for l in LANGS) + ' |', '| --- |' + ' ---: |' * 7]
    LABEL = dict(syllables='Syllables', phonemes='Phonemes', chars='Characters', chars_nospace='Characters without spaces', words='Words')
    T += [f'| {LABEL[m]} | ' + ' | '.join(f"{S['means'][m][l]:.1f}" for l in LANGS) + ' |' for m in METRICS]
    for title, d in (('All meanings', S['all']), (f"Short expressions ({S['short']['items']})", S['short']), (f"Joined sentences: cause and compound ({S['joined']['items']})", S['joined']), ('Complex text (16)', S['complex'])):
        T += ['', f'## {title}: Kaisu against each language', '', '| | ' + ' | '.join(NAME[l] for l in OTHER) + ' |', '| --- |' + ' ---: |' * 6] + [f'| {LABEL[m]} | ' + ' | '.join(f"{pct(d[m][l]['diff'])} [{pct(d[m][l]['ci'][0])}, {pct(d[m][l]['ci'][1])}]" for l in OTHER) + ' |' for m in METRICS]
    for m in ('syllables', 'chars'):
        T += ['', f'## {LABEL[m]} by category', '', '| Category | ' + ' | '.join(NAME[l] for l in OTHER) + ' |', '| --- |' + ' ---: |' * 6] + [f"| {c.replace('_', ' ')} | " + ' | '.join(pct(S['by_category'][c][m][l]['diff']) for l in OTHER) + ' |' for c in cats]
    T += ['', '## Share of meanings in which Kaisu is shorter (equal)', '', '| | ' + ' | '.join(NAME[l] for l in OTHER) + ' |', '| --- |' + ' ---: |' * 6] + [f'| {LABEL[m]} | ' + ' | '.join(f"{S['all'][m][l]['shorter']:.0%} ({S['all'][m][l]['equal']:.0%})" for l in OTHER) + ' |' for m in METRICS]
    open(B + '/results/tables.md', 'w', encoding='utf8').write('\n'.join(T) + '\n')
    print(open(B + '/results/tables.md', encoding='utf8').read()); print(json.dumps({k: S[k] for k in ('column_script', 'density_vs_english', 'function_words', 'agreement_marks', 'left_to_context', 'irregular_verbs', 'kaisu_ambiguity', 'learning_load', 'first_version_syllables')}, ensure_ascii=False))
if __name__ == '__main__': main()
