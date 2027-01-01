#!/usr/bin/env python3
"""Turn every natural-language sentence into its spoken words, syllables and phonemes, and store them in data/spoken/LANG.tsv
(item, word, syllables, phonemes). The stored files are in the repository, so measure.py does not need these libraries.

  prepare_spoken.py CMUDICT.txt        needs: num2words, pypinyin, jieba

Rules
  en  CMUdict, always the variant with FEWER syllables (this favours English); diphthongs count as one phoneme. Words not in it: table OOV.
  es  spelling rules; h is silent; qu, gu, ch, ll, rr are one phoneme. Diphthongs count as two phonemes, as in Kaisu.
  eo  one letter, one phoneme; one syllable per vowel.      tr  the same; ğ is not counted as a phoneme.
  vi  one syllable per written syllable; onset, glide, vowels and final are counted; the tone is not.
  zh  one syllable per character; pinyin initial and final; the tone is not counted. Words: jieba.
Numbers are counted as they are read aloud."""
import csv, os, re, sys, unicodedata
import jieba, logging
from num2words import num2words
from pypinyin import lazy_pinyin, Style
jieba.setLogLevel(logging.ERROR)
B = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
CMU = {}
def load_cmu(path):
    for x in open(path, encoding='utf8', errors='ignore'):
        w, _, p = x.split('#')[0].strip().partition(' ')
        w = re.sub(r'\(\d\)$', '', w).lower(); p = p.split(); k = sum(y[-1].isdigit() for y in p)
        if w and k and (w not in CMU or k < sum(y[-1].isdigit() for y in CMU[w])): CMU[w] = p
    for w in ('fire', 'hour', 'our', 'tired', 'power', 'flower', 'flowers', 'hours'): CMU[w] = [x for x in CMU[w] if x not in ('ER0', 'AH0')] + (['R'] if 'ER0' in CMU[w] else [])
OOV = {k: v.split() for k, v in {
 'tatoeba': 'T AA0 T OW0 EH1 B AH0', 'yamada': 'Y AH0 M AA1 D AH0', 'muiriel': 'M Y UH1 R IY0 EH0 L', 'waikiki': 'W AY2 K IY0 K IY1', 'bipedal': 'B AY0 P EH1 D AH0 L', 'australopithecus': 'AO2 S T R AH0 L OW0 P IH1 TH AH0 K AH0 S',
 'sahelanthropus': 'S AH0 HH EH0 L AE1 N TH R AH0 P AH0 S', 'topography': 'T AH0 P AA1 G R AH0 F IY0', 'meti': 'M EH1 T IY0', 'isis': 'AY1 S IH0 S', 'sintra': 'S IH1 N T R AH0', 'rem': 'R EH1 M', 'casa': 'K AA1 S AH0', 'branca': 'B R AE1 NG K AH0',
 'repatriate': 'R IY0 P EY1 T R IY0 EY2 T', 'specializations': 'S P EH2 SH AH0 L AH0 Z EY1 SH AH0 N Z', 'prides': 'P R AY1 D Z', 'splendours': 'S P L EH1 N D ER0 Z', 'koala': 'K OW0 AA1 L AH0', 'goodbyes': 'G UH2 D B AY1 Z', 'atheist': 'EY1 TH IY0 IH0 S T', 'cubs': 'K AH1 B Z', 'lucid': 'L UW1 S AH0 D',
 'tv': 'T IY1 V IY1', 'u': 'Y UW1', 'mt': 'M AW1 N T', 'fuji': 'F UW1 JH IY0', 'tatoebaya': 'T', 'p': 'P IY1', 'm': 'EH1 M', 'jr': 'JH UW1 N Y ER0'}.items()}
MISSING = set()
def en(w):
    k = w.lower()
    for c in (k, k.replace("'", ''), k[:-2] if k.endswith("'s") else k):
        p = CMU.get(c) or OOV.get(c)
        if p:
            p = list(p)
            if c == k[:-2] and k.endswith("'s"): p += (['IH0', 'Z'] if p[-1] in ('S', 'Z', 'SH', 'ZH', 'CH', 'JH') else ['Z'])
            return sum(x[-1].isdigit() for x in p), p
    MISSING.add(w); return 1, list(k)
def es(w):
    k = w.lower()
    if k == 'y': return 1, ['i']
    if k in ('p', 'm'): return (1, ['p', 'e']) if k == 'p' else (2, list('eme'))      # p. m.
    k = re.sub(r'y(?![aeiouáéíóú])', 'i', k); k = re.sub(r'qu(?=[eiéí])', 'k', k); k = re.sub(r'gu(?=[eiéí])', 'g', k); n = 0
    for g in re.findall(r'[aeiouáéíóúü]+', k.replace('h', '')):
        prev = ''; m = 0
        for c in g:
            strong = c in 'aeoáéóíú'
            if not prev: m = 1
            elif (strong and prev in 'aeoáéóíú') or c in 'íú': m += 1
            prev = c if not (c in 'iuü' and prev in 'aeoáéó' and prev) else 'i'
        n += m
    return max(n, 1), list(re.sub(r'rr', 'r', re.sub('h', '', k.replace('ch', 'C').replace('ll', 'L'))).replace('x', 'ks'))
def eo(w):
    k = unicodedata.normalize('NFC', w.lower()); return max(1, len(re.findall('[aeiou]', k))), [c for c in k if c.isalpha()]
def tr(w):
    k = w.replace('I', 'ı').replace('İ', 'i').lower(); return max(1, len(re.findall('[aeıioöuüâîû]', k))), [c for c in k.replace('x', 'ks') if c.isalpha() and c != 'ğ']
ONSET = 'ngh ng nh ch gh gi kh ph th tr qu'.split()
def vi(w):
    k = ''.join(c for c in unicodedata.normalize('NFD', w.lower()) if c not in '\u0300\u0301\u0303\u0309\u0323'); k = unicodedata.normalize('NFC', k); p = []
    g = re.findall('[aăâeêioôơuưy]+', k)
    if len(g) > 1 and not re.fullmatch('(gi|qu).*', k): return len(g), [c for c in k if c.isalpha()]   # a foreign name
    o = next((x for x in ONSET if k.startswith(x) and len(k) > len(x)), None)
    if o == 'gi' and not re.match('gi[aăâeêoôơuư]', k): o = None
    if o: p = ['k', 'w'] if o == 'qu' else [o]; k = k[len(o):]
    elif k and k[0] not in 'aăâeêioôơuưy': p = [k[0]]; k = k[1:]
    m = re.fullmatch('([aăâeêioôơuưy]*)(.*)', k); p += list(m[1]); p += [m[2]] if m[2] in ('ng', 'nh', 'ch') else list(m[2]); return 1, p
def zh_number(n):
    d = '零一二三四五六七八九'; n = int(n)
    if n < 10: return d[n]
    o = ''; zero = False
    for v, u in ((10 ** 8, '亿'), (10 ** 4, '万'), (1000, '千'), (100, '百'), (10, '十')):
        q, n = divmod(n, v)
        if q: o += ('零' if zero else '') + ('' if u == '十' and q == 1 and not o else zh_number(q)) + u; zero = False
        elif o and n: zero = True
    return o + (('零' if zero else '') + d[n] if n else '')
def zh_text(t):
    t = ''.join(unicodedata.normalize('NFKC', c) if c in '０１２３４５６７８９' else c for c in t)
    t = re.sub(r'(\d{4}) ?年', lambda m: ''.join('零一二三四五六七八九'[int(c)] for c in m[1]) + '年', t); t = re.sub(r'(\d+)[：:]0?(\d+)', lambda m: zh_number(m[1]) + '点零' + zh_number(m[2]), t)
    return re.sub(r'\d+', lambda m: zh_number(m[0]), t)
def zh_word(w):
    if re.fullmatch(r'[A-Za-z]+', w): return en(w)
    a = lazy_pinyin(w, style=Style.INITIALS, strict=True); b = lazy_pinyin(w, style=Style.FINALS, strict=True); p = []
    for x, y in zip(a, b): p += ([x] if x else []) + re.findall('ng|.', y)
    return len(w), p
def numbers(t, l):
    t = t.replace('’', "'").replace('‘', "'")
    if l == 'zh': return zh_text(t)
    t = re.sub(r'(\d+):0?(\d+)', lambda m: m[1] + ('' if m[2] == '0' else ' ' + m[2]), t)
    if l == 'en': t = re.sub(r'(\d+)(?:st|nd|rd|th)\b', lambda m: ' ' + num2words(int(m[1]), to='ordinal') + ' ', t)
    def f(m):
        x = m[0]
        if l == 'en' and re.fullmatch(r'1[1-9]\d\d', x): return ' ' + num2words(int(x), to='year') + ' '
        return ' ' + num2words(float(x.replace(',', '.')) if re.search('[.,]', x) else int(x), lang=l).replace('-', ' ') + ' '
    return re.sub(r'\d+(?:[.,]\d+)?', f, t)
def words(t, l):
    t = numbers(t, l)
    if l == 'zh': return [w for w in jieba.cut(t) if re.search(r'\w', w)]
    if l in ('tr', 'eo', 'es', 'vi'): t = t.replace("'", '')        # Turkish writes an apostrophe before the suffixes of a name
    return [w.strip("'") for w in re.findall(r"[^\W\d_]+(?:'[^\W\d_]+)*'?", unicodedata.normalize('NFC', t)) if w.strip("'")]
F = dict(en=en, es=es, eo=eo, tr=tr, vi=vi, zh=zh_word)
def main():
    load_cmu(sys.argv[1]); os.makedirs(B + '/data/spoken', exist_ok=True)
    rows = list(csv.DictReader(open(B + '/corpus/parallel.tsv', encoding='utf8'), delimiter='\t', quoting=csv.QUOTE_NONE))
    for l, f in F.items():
        with open(f'{B}/data/spoken/{l}.tsv', 'w', encoding='utf8') as o:
            o.write('item\tword\tsyllables\tphonemes\n')
            for r in rows:
                for w in words(r[l], l): s, p = f(w); o.write(f"{r['id']}\t{w}\t{s}\t{' '.join(p)}\n")
    if MISSING: print('not in CMUdict:', sorted(MISSING))
if __name__ == '__main__': main()
