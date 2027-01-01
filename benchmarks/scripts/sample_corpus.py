#!/usr/bin/env python3
"""Draw the benchmark corpus. Nobody picks or drops a sentence because of its length or of any result.

  sample_corpus.py DOWNLOADS_DIR USED_SENTENCES.txt OUT.tsv [--counts]

Sources, all with HUMAN translations:
  Tatoeba      (CC BY 2.0)     English sentences directly linked to es, zh, tr, vi and eo.
  FLORES-200   (CC BY-SA 4.0)  professional translations of news and encyclopedic text.
For each category the candidates are found with a fixed pattern on the English text, shuffled with a fixed seed,
and listed in that order. The first 16 that pass the equivalence review (review.tsv) form the corpus.
If a sentence has several translations, the one with the lowest Tatoeba id (the oldest) is used, always."""
import bz2, random, re, sys
SEED, PER_CATEGORY, QUEUE = 20270101, 16, 40
LANGS = [('es', 'spa'), ('zh', 'cmn'), ('tr', 'tur'), ('vi', 'vie'), ('eo', 'epo')]
FLORES = dict(en='eng_Latn', es='spa_Latn', zh='zho_Hans', tr='tur_Latn', vi='vie_Latn', eo='epo_Latn')
V_DAILY = r"eat|ate|drink|drank|cook\w*|wash\w*|clean\w*|sleep|slept|walk\w*|work\w*|study|studie[sd]|studying|read\w*|play\w*|watch\w*|buy|bought|drive|drove|swim|swam|run|ran|sing|sang|write|wrote|open\w*|clos\w+|wear|wore|sit|sat|get up|got up|go to (?:bed|school|work)|went to (?:bed|school|work)|listen\w*|speak|spoke"
CATEGORIES = [   # name, lowest and highest number of English words, pattern, excluded pattern
 ('greetings', 1, 14, r"\b(hello|hi|good (morning|afternoon|evening|night)|goodbye|bye|see you|welcome|thank|thanks|nice to meet|pleased to meet|how are you|how have you been|congratulations|happy (birthday|new year)|merry christmas|take care|good luck|have a (nice|good)|sorry|excuse me|cheers)\b", None),
 ('introductions', 2, 16, r"\b(my name|your name|i'?m from|i come from|i live in|i was born|years old|i am an?|i'm an?|i work (as|for|in|at)|my (job|hobby|hobbies|native)|i speak)\b", r"\?"),
 ('basic_needs', 2, 14, r"\b(hungry|thirsty|tired|sick|ill|hurts?|pain|ache|headache|fever|cold|hot|sleepy|water|food|bathroom|toilet|doctor|hospital|medicine|help|need|needs)\b", None),
 ('everyday_actions', 3, 14, rf"^(i|you|he|she|we|they|tom|mary|my \w+|the \w+)\b.*\b({V_DAILY})\b", r"\?|n't|\bnot\b|\bnever\b|\bbecause\b|\bif\b"),
 ('descriptions', 3, 14, r"^(the|this|that|his|her|its|it|he|she|they|these|those|my|your|our|tom|mary)\b.*\b(is|are|was|were|looks?|has|have)\b", r"\?|n't|\bnot\b|\b(in|at|on|because|if|when)\b"),
 ('locations', 3, 16, r"\b(where|here|there|near|next to|behind|in front of|under|above|between|inside|outside|left|right|north|south|east|west|far|station|street|in (the|a|an|my|this|that) \w+|on (the|a|an|my|this|that) \w+|at (the|a|an|my|this|that) \w+)\b", r"\bon the (one|other) hand\b"),
 ('relationships', 3, 16, r"\b(mother|father|parents|brother|sister|wife|husband|son|daughter|uncle|aunt|cousin|grand(mother|father|son|daughter|parents)|friends?|girlfriend|boyfriend|neighbou?rs?|married|family|children|love[sd]? (him|her|you|me))\b", None),
 ('questions', 2, 16, r"\?$", None),
 ('negations', 2, 16, r"n't\b|\b(not|never|no|nobody|nothing|none|without)\b", r"\?"),
 ('instructions', 2, 16, r"^(please )?(don't|do not|open|close|shut|put|take|turn|write|read|wash|cut|add|press|keep|go|come|bring|wait|try|use|make|give|stop|look|listen|tell|let|leave|sit|stand|clean|check|fill|follow|hold|push|pull|remove|start|stay|help|show|call|answer|choose|always|never|be|pay|speak|get|pass|lend)\b", r"\?"),
 ('time', 3, 16, r"\b(yesterday|today|tomorrow|tonight|now|soon|already|yet|still|ago|before|after|until|since|o'clock|morning|afternoon|evening|night|week|month|year|hours?|minutes?|days?|monday|tuesday|wednesday|thursday|friday|saturday|sunday|january|february|march|april|june|july|august|september|october|november|december|always|often|usually|sometimes)\b", None),
 ('cause', 4, 24, r"\b(because|so that|since|therefore|due to|so \w+ that|that's why|as a result|caused?|if)\b|, so\b", None),
 ('compound', 6, 24, r"(,|\b(and|but|or|while|when|who|which|whose|whether|unless|although|though)\b).+\b(is|are|was|were|has|have|had|do|does|did|will|would|can|could|\w+ed)\b", None),
]
norm = lambda s: re.sub(r'\W+', ' ', s.lower()).strip()

def read_sentences(d, code, wanted):
    o = {}
    with bz2.open(f'{d}/{code}_sentences.tsv.bz2', 'rt', encoding='utf8') as f:
        for x in f:
            p = x.rstrip('\n').split('\t')
            if len(p) == 3 and int(p[0]) in wanted: o[int(p[0])] = p[2]
    return o

def tatoeba(d):
    links = {}
    for l, code in LANGS:
        m = {}
        with bz2.open(f'{d}/eng-{code}_links.tsv.bz2', 'rt') as f:
            for x in f: a, b = map(int, x.split()); m.setdefault(a, []).append(b)
        links[l] = m
    ids = set.intersection(*(set(m) for m in links.values()))
    text = {l: read_sentences(d, code, {b for i in ids for b in links[l][i]}) for l, code in LANGS}
    en = read_sentences(d, 'eng', ids); rows = []
    for i in sorted(en):
        t = {l: next((text[l][b] for b in sorted(links[l][i]) if b in text[l]), None) for l, _ in LANGS}
        if all(t.values()): rows.append((f'tatoeba:{i}', en[i], t))
    return rows

def flores(d):
    rows = []
    for s in ('dev', 'devtest'):
        t = {l: open(f'{d}/fl/flores200_dataset/{s}/{c}.{s}', encoding='utf8').read().split('\n')[:-1] for l, c in FLORES.items()}
        rows += [(f'flores:{s}:{i}', t['en'][i], {l: t[l][i] for l, _ in LANGS}) for i in range(len(t['en']))]
    return rows

def main():
    d, used_path, out = sys.argv[1:4]; rnd = random.Random(SEED)
    used = {norm(x) for x in open(used_path, encoding='utf8') if x.strip()}
    T, F = tatoeba(d), flores(d); print('Tatoeba sentences with the five translations:', len(T), '· FLORES:', len(F)); rows = []
    for name, lo, hi, pat, no in CATEGORIES + [('complex', 1, 99, r'.', None)]:
        pool = F if name == 'complex' else T
        c = [r for r in pool if lo <= len(r[1].split()) <= hi and re.search(pat, r[1], re.I) and not (no and re.search(no, r[1], re.I))]
        rnd.shuffle(c); k = 0
        for src, en, t in c:
            if norm(en) in used: continue
            used.add(norm(en)); k += 1; rows.append([name, str(k), src, en] + [t[l] for l, _ in LANGS])
            if k == QUEUE: break
        print(f'{name:18s} candidates {len(c):5d} · queued {k}')
    if '--counts' in sys.argv: return
    with open(out, 'w', encoding='utf8') as f:
        f.write('\t'.join(['category', 'order', 'source', 'en'] + [l for l, _ in LANGS]) + '\n')
        for r in rows: f.write('\t'.join(x.replace('\t', ' ') for x in r) + '\n')
if __name__ == '__main__': main()
