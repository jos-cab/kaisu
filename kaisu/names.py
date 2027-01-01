"""Names (CLD-28): one syllable per vowel, never adding vowels. It starts from the PRONUNCIATION in its own language.
adapt(ipa) -> form; from_letters(word) guesses the pronunciation from the spelling, only when it is not known."""
import re, unicodedata
from .phonology import DIPHTHONGS, CLUSTERS
CLASE = {k: c for c, ks in dict(p='p f ɸ', b='b v β ʋ', t='t θ ʈ', d='d ð ɖ', k='k q', g='g ɡ ɣ', m='m', n='n ɲ ŋ', l='l r ɾ ʁ ɹ ʎ ɫ ɻ', j='j', w='w ɥ',
         h='h x χ ħ ɦ', c='tʃ tɕ ʈʂ tʂ ts ʃ ɕ ʂ dʒ dʑ ʒ', s='s z').items() for k in ks.split()}
VOCAL = {**dict.fromkeys('iɪyɨ', 'i'), **dict.fromkeys('eɛəøœɝ', 'e'), **dict.fromkeys('aɑɐæʌ', 'a'), **dict.fromkeys('oɔɒ', 'o'), **dict.fromkeys('uʊɯ', 'u')}
OCLUSIVAS, LIQUIDAS = set('ptkbdg'), set('ljw')
CIERRE = {**dict.fromkeys('mn', 'n'), 'l': 'l', **dict.fromkeys('ptkbdg', 'k')}


def sonidos(ipa):
    x = ''.join(c for c in unicodedata.normalize('NFD', ipa) if c not in "ːʰʲˈˌ.̯̃͡' -")
    o, i = [], 0
    while i < len(x):
        for k in (2, 1):
            if x[i:i + k] in CLASE or x[i:i + k] in VOCAL:
                o.append(x[i:i + k]); i += k; break
        else:
            raise ValueError(f'sound without an equivalent: {x[i]} in {ipa}')
    return o


def adapt_sounds(S):
    """list of sounds already mapped to letters of the language -> form"""
    F = []
    for x in S:                                        # vowel + i/u (or j/w) that does not open another syllable = diphthong
        F.append(x)
    i, U = 0, []
    while i < len(F):
        a, b = F[i], F[i + 1] if i + 1 < len(F) else ''
        d = a + {'j': 'i', 'w': 'u'}.get(b, b)
        sig = F[i + 2] if i + 2 < len(F) else ''
        if d in DIPHTHONGS and not (b in 'jw' and sig in tuple('ieaou')):
            U.append(d); i += 2
        else:
            U.append(a); i += 1
    esv = lambda x: x[0] in 'ieaou'
    V = [k for k, x in enumerate(U) if esv(x)]
    if not V:                                          # a name without a vowel gets a single e
        U = U[:1] + ['e'] + U[1:]; V = [1]
    sil, ini = [], 0
    for n, k in enumerate(V):
        C = U[ini:k]; v = U[k]; g = ''
        if len(C) > 1 and C[-1] in CLUSTERS and C[-2] in CLUSTERS[C[-1]][0] and v in CLUSTERS[C[-1]][1] + CLUSTERS[C[-1]][2]:
            g = C.pop()
        if not C:
            o = 'h' if n == 0 or U[V[n - 1]][-1] == 'a' else 'j' if U[V[n - 1]][-1] in 'ie' else 'w'
        elif n == 0:
            o = C[1] if C[0] == 's' and len(C) > 1 else C[0]
        else:
            o = C[-2] if len(C) > 1 and C[-1] in LIQUIDAS and C[-2] not in LIQUIDAS | {'n', 'm'} else C[-1]
            p = C[0]
            if len(C) > 1 and p in CIERRE and not (p is o and len(C) == 2 and C[-1] in LIQUIDAS) and not sil[-1][1].endswith(('ai', 'au', 'oi')):
                sil[-1][1] += CIERRE[p]
            elif len(C) > 1 and p in 'mn' and len(C) > 1:
                sil[-1][1] += 'n'
        if o == 's' and n == 0:
            o = 'c'
        if o + g + v[0] in ('ji', 'wu'):
            o = 'h'
        if o == 's': g = ''
        sil.append([o + g, v]); ini = k + 1
    for c in U[ini:]:
        if c in CIERRE and (len(sil[-1][1]) == 1 or CIERRE[c] == 'n'):
            sil[-1][1] += CIERRE[c]; break
    W = [a + b for a, b in sil]
    for k in range(1, len(W)):                         # «wise» is the closing word: a name never contains it
        if W[k - 1] == 'wi' and W[k] == 'se':
            W[k] = 'ce'
    return ''.join(W)


def adapt(ipa):
    return adapt_sounds([CLASE.get(x) or VOCAL[x] for x in sonidos(ipa)])


def acronym(letras):
    """one syllable per letter: consonant + e; vowel with h"""
    eq = {'f': 'p', 'v': 'b', 'z': 'c', 's': 'c', 'r': 'l', 'q': 'k', 'x': 'g', 'y': 'j'}
    return ''.join('h' + c if c in 'aeiou' else eq.get(c, c) + 'e' for c in letras.lower())


def from_letters(w):
    w = unicodedata.normalize('NFD', w.lower()); w = ''.join(c for c in w if c.isalpha())
    w = re.sub('sch|sh|ch', 'ʃ', re.sub('ph', 'f', re.sub('qu', 'k', re.sub('th', 't', re.sub('ck', 'k', w)))))
    w = re.sub(r'([a-zʃ])\1', r'\1', w)
    m = {'c': 'k', 'x': 'ks', 'q': 'k', 'y': 'i'}
    return adapt(''.join(m.get(c, c) for c in w))
