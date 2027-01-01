"""Gloss <-> canonical text (Latin transcription) and pronunciation."""
import re
from .lexicon import roots, by_form
from .phonology import ipa, split_words, syllabify, GRID, SYLLABLES, INTERNAL
from .names import from_letters, acronym
PUN = set('.,?!:;()"«»')
GR = {g.upper(): g for g in GRID}


def is_acronym(w): return len(w) > 1 and w.isupper() and not re.search('[AEIOUY]', w)

def name_form(w, pron=None):
    """pron: function word -> adapted form, to use a known pronunciation"""
    if w[0] == '=':                                     # «==Form»: a name already adapted is left as it is
        f = w[1:].lower()
        try: ok = all(p in SYLLABLES for p in syllabify(f) if p[0] != INTERNAL)
        except ValueError: ok = False
        if not ok: raise ValueError(f'«{w[1:]}» is not an adapted name')
        return f.capitalize()
    ps = [p for p in re.split('[_-]', w) if p]
    return ''.join(acronym(p) if is_acronym(p) else (pron or from_letters)(p) for p in ps).capitalize()

def word(t, pron=None):
    R = roots()
    if t in GR: return GR[t]
    if t[0] == '=': return name_form(t[1:], pron)
    if '-' in t:
        o = []; ps = t.split('-'); k = 0
        while k < len(ps):
            if ps[k][:1] == '=': o.append(name_form('-'.join(ps[k:])[1:], pron)); break
            o.append(R[ps[k]]['form']); k += 1
        return '-'.join(o)
    return R[t]['form']

def write(glosa, pron=None):
    """gloss -> canonical text"""
    o, pega, com = [], False, False
    for t in glosa.split():
        if t in '.,?!:;)' or (t == '"' and com):
            if t == '"': com = False; t = '»'
            o[-1] += t; continue
        if t in '("':
            if t == '"': com = True; t = '«'
            if pega: o[-1] += t
            else: o.append(t)
            pega = True; continue
        w = word(t, pron)
        if pega: o[-1] += w; pega = False
        else: o.append(w)
    return ' '.join(o)

def read(text):
    """canonical text -> gloss. Names (with a capital) come back as ==Form"""
    F = by_form(); inv = {v: k for k, v in GR.items()}; o = []
    for t in re.findall(r'[A-Za-z]+(?:-[A-Za-z]+)*|[.,?!:;()"«»]', text):
        if t in PUN: o.append('"' if t in '«»' else t); continue
        ps = []
        for p in t.split('-'):
            if p in inv: ps.append(inv[p])
            elif p in F: ps.append(F[p]['id'])
            elif p[0].isupper(): ps.append('==' + p)
            else: raise ValueError(f'«{p}» is not in the dictionary')
        o.append('-'.join(ps))
    return ' '.join(o)

def spoken_words(glosa, pron=None):
    """what is pronounced: compounds are their words in a row; punctuation is silent"""
    o = []
    for t in glosa.split():
        if t in PUN: continue
        o += [(w.lower(), 'nombre' if w[0].isupper() else 'palabra') for w in word(t, pron).split('-')]
    return o

def pronounce(glosa, pron=None):
    return ' '.join(ipa(w).strip('/') for w, _ in spoken_words(glosa, pron))

def hear(cadena):
    """string of sounds without pauses or spaces -> gloss. A name is recognised because it stands between the mark and the closing word (or the end)."""
    F = by_form(); inv = {v: k for k, v in GR.items()}; o = []; nom = None
    for w in split_words(cadena):
        if nom is not None:
            if F.get(w, {}).get('id') != 'closer': nom += w; continue
            o += ['==' + nom.capitalize(), 'closer']; nom = None; continue
        if w in inv: o.append(inv[w])
        elif w in F:
            o.append(F[w]['id'])
            if o[-1] == 'name_mark': nom = ''
        else: raise ValueError(f'«{w}» is not in the dictionary')
    if nom: o.append('==' + nom.capitalize())
    return ' '.join(o)
