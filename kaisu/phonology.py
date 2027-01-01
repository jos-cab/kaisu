"""Official phonology 1.0: inventory, syllable, word and boundaries. Rules: docs/en/phonology.md.

A word is one syllable, or one syllable plus one or two internal parts s + rhyme.
There is a word boundary before every syllable that does not begin with s."""
import re

INITIALS = 'p t k b d g m n l j w h c'.split()
INTERNAL = 's'
VOWELS = 'i e a o u'.split()
DIPHTHONGS = 'ai au oi'.split()
FINALS = 'n l k'.split()
CLUSTERS = {'j': ('p b g m h'.split(), 'a o u'.split(), ['au']),     # glide: consonants that take it, vowels, diphthongs
          'w': ('t d g h'.split(), 'a e i'.split(), ['ai'])}
FORBIDDEN = {'ji', 'wu'}
IPA = {'j': 'j', 'w': 'w', 'c': 't͡ʃ', 'h': 'h', 'ai': 'ai̯', 'au': 'au̯', 'oi': 'oi̯'}
WEAK_CONTRASTS = ('ptk', 'bdg', 'mn', 'ie', 'ou')

PERSONS = {'m': 'I', 't': 'you', 'l': 'he, she, it; noun subject', 'd': 'we', 'g': 'they; people in general', 'c': 'relative'}
TENSES = {'i': 'present or general', 'a': 'past', 'u': 'future', 'e': 'conditional', 'o': 'not the subject, or a wish'}
GRID = [p + v for p in PERSONS for v in TENSES]


def rimes():
    return [v + f for v in VOWELS for f in [''] + FINALS] + DIPHTHONGS + [d + 'n' for d in DIPHTHONGS]


def syllables():
    """The 447 syllables that can begin a word."""
    s = [c + r for c in INITIALS for r in rimes() if (c + r)[:2] not in FORBIDDEN]
    for g, (cons, voc, dip) in CLUSTERS.items():
        s += [c + g + v + f for c in cons for v in voc for f in [''] + FINALS] + [c + g + d for c in cons for d in dip]
    return s


SYLLABLES = frozenset(syllables())
RIMES = frozenset(rimes())


def parts(silaba):
    """syllable -> (consonant, glide, nucleus, final)"""
    o, r, g = silaba[0], silaba[1:], ''
    if r[0] in 'jw':
        g, r = r[0], r[1:]
    return (o, g, r[:2], r[2:]) if r[:2] in DIPHTHONGS else (o, g, r[0], r[1:])


def errors(word):
    """Reasons why a word is not valid; an empty list if it is."""
    if not word:
        return ['empty']
    raros = sorted(set(word) - set(''.join(INITIALS) + INTERNAL + ''.join(VOWELS)))
    if raros:
        return ['sounds outside the inventory: ' + ' '.join(raros)]
    if word[0] == INTERNAL:
        return ['s cannot begin a word']
    primera, *resto = word.split(INTERNAL)
    e = [] if primera in SYLLABLES else [f'«{primera}» is not a syllable']
    e += [f'«s{r}» is not s + rhyme' for r in resto if r not in RIMES]
    if len(resto) > 2:
        e.append('more than three syllables')
    return e


def is_valid(word):
    return not errors(word)


def count_syllables(word):
    return len(re.findall('ai|au|oi|[ieaou]', word))


def syllabify(cadena):
    """String of sounds -> syllables. A final stays in its syllable only if no vowel follows."""
    sil, i, n = [], 0, len(cadena)
    while i < n:
        j = i + 1
        if j < n and cadena[j] in 'jw':
            j += 1
        if j >= n or cadena[j] not in VOWELS:
            raise ValueError(f'cannot split into syllables from «{cadena[i:]}»')
        dip = cadena[j:j + 2] in DIPHTHONGS
        j += 2 if dip else 1
        if j < n and cadena[j] in (['n'] if dip else FINALS):
            k = j + 1
            vocal = k < n and cadena[k] in VOWELS
            grupo = k + 1 < n and cadena[k] in 'jw' and cadena[j] in CLUSTERS[cadena[k]][0]
            if not vocal and not grupo:
                j += 1
        sil.append(cadena[i:j])
        i = j
    return sil


def split_words(cadena):
    """String of sounds without pauses -> words: a boundary before every syllable that does not begin with s."""
    pal = []
    for s in syllabify(cadena):
        if s[0] == INTERNAL and pal:
            pal[-1] += s
        else:
            pal.append(s)
    return pal


def weak_key(forma):
    """Two forms with the same key differ only by weak contrasts."""
    t = {c: g[0].upper() for g in WEAK_CONTRASTS for c in g}
    return ''.join(t.get(c, c) for c in forma)


def merged(a, b):
    """What is heard if two equal consonants at a boundary merge into one; None if there is no risk."""
    return a[:-1] + b if a[-1] in FINALS and a[-1] == b[0] else None


def ipa(word):
    o, i = '', 0
    while i < len(word):
        if word[i:i + 2] in DIPHTHONGS:
            o += IPA[word[i:i + 2]]; i += 2
        else:
            o += IPA.get(word[i], word[i]); i += 1
    return '/' + o.replace('s', '.s') + '/'
