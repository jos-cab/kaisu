"""Kaisu from the command line. Python 3.11 or later; nothing else, except for drawing PNG files.

  python3 -m kaisu search water              look a word up by Spanish, English, identifier or form
  python3 -m kaisu write "MI want water ."   gloss -> text and pronunciation
  python3 -m kaisu read "mi wal man."        text -> gloss and meaning, word by word
  python3 -m kaisu check "mi wal man."       do the words exist and is the sentence correct?
  python3 -m kaisu parse "mi wal man."       the official reading, and how many structures are possible
  python3 -m kaisu split miwalman            divide a string without spaces into words
  python3 -m kaisu hear miwalman             from a string without spaces to a gloss (names between nisu and wise)
  python3 -m kaisu name "pedɾo"              adapt a name from its pronunciation (IPA); --letters, from its spelling
  python3 -m kaisu number 1906               say a number
  python3 -m kaisu draw "mi wal man." -o out.svg   write it in the column script (.svg or .png)
  python3 -m kaisu measure "MI want water ." syllables and sounds"""
import argparse, os, re, sys, unicodedata
from . import phonology as F, grammar as G, names, numbers, text
from .lexicon import roots, compounds, CLASSES


def plain(s): return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if not unicodedata.combining(c))


def to_gloss(x):
    """accepts a gloss or canonical text"""
    R = roots(); words = [w for w in (w.strip('.,?!:;()"') for w in x.replace('«', ' ').replace('»', ' ').split()) if w]; forms = {r['form'] for r in R.values()}
    is_gloss = lambda w: w in text.GR or w[0] == '=' or all(u in R or u[:1] == '=' for u in w.split('-'))
    if all(map(is_gloss, words)) and not all(w in forms for w in words): return ' '.join(re.sub(r'([.,?!:;()"])', r' \1 ', x).split())
    return text.read(x)


def meaning(t, spanish=False):
    R = roots()
    if t in text.GR: return f'{F.PERSONS[text.GR[t][0]]} · {F.TENSES[text.GR[t][1]]}'
    if t[0] == '=': return 'name: ' + t.lstrip('=')
    if t in compounds(): return compounds()[t]['gloss_es' if spanish else 'gloss_en']
    return ' + '.join(R[u]['gloss_es' if spanish else 'definition_en'] if u in R else u for u in t.split('-'))


def problems(x):
    """-> (list of problems, gloss)"""
    try: g = to_gloss(x)
    except ValueError as e: return [str(e)], None
    p = []
    for s in G.sentences(g):
        try: n, _ = G.parse(s)
        except G.GlossError as e: p.append(str(e)); continue
        if not n: p.append(f'the grammar does not allow: {text.write(" ".join(s))}  ({" ".join(s)})')
    return p, g


def search(q):
    k = plain(q); found = []; cut = lambda s: [plain(x.strip()) for x in re.split(r'[(),;]', s)]
    for r in roots().values():
        es = cut(r['gloss_es']); en = plain(r['definition_en'])
        s = 0 if k in (r['id'], r['form']) or k in es else 1 if any(k in e.split() for e in es) else 2 if k in re.sub('[,.;:]', ' ', en).split() else 9
        if s < 9: found.append((s, r['id'], r))
    for r in compounds().values():
        if k in cut(r['gloss_es'] + ',' + r['gloss_en']) or k in (r['id'], r['form']): found.append((0, r['id'], r))
    for _, _, r in sorted(found, key=lambda x: x[:2])[:12]:
        if 'frame' not in r: print(f"{r['form']}   [{r['id']}]  {r['gloss_en']} · {r['gloss_es']}  (compound)" + (f"\n    {r['definition_en']}\n    {r['definition_es']}" if r['definition_en'] else '')); continue
        print(f"{r['form']}   {r['pronunciation']}  [{r['id']}]  {CLASSES[r['class']]}{' · frame ' + r['frame'] if r['frame'] else ''}\n    {r['definition_en']}\n    {r['gloss_es']}: {r['definition_es']}\n    {text.write(r['example_gloss'])}  —  {r['example_en']}  —  {r['example_es']}")
    if not found: print('nothing found')
    return 0 if found else 1


def main(argv=None):
    p = argparse.ArgumentParser(prog='kaisu', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('command', choices='search write read check parse split hear name number draw measure'.split()); p.add_argument('text', nargs='+'); p.add_argument('-o', '--output', default='out.svg')
    p.add_argument('--letters', action='store_true', help='name: start from the spelling'); p.add_argument('--spanish', action='store_true', help='read: meanings in Spanish'); p.add_argument('--width', type=float, help='draw: width of a line'); p.add_argument('--wide', action='store_true', help='draw: wider spacing')
    a = p.parse_args(argv); x = ' '.join(a.text)
    if a.command == 'search': return search(x)
    if a.command == 'split': print(' '.join(F.split_words(x))); return 0
    if a.command == 'hear': print(text.hear(x)); return 0
    if a.command == 'name': f = (names.from_letters if a.letters else names.adapt)(x); print(f.capitalize(), F.ipa(f)); return 0
    if a.command == 'number': g = ' '.join(numbers.say(x)); print(f'{text.write(g)} [{g}]'); return 0
    bad, g = problems(x)
    if bad: print('\n'.join('ERROR: ' + z for z in bad), file=sys.stderr); return 1
    if a.command == 'check': print('correct')
    elif a.command == 'write': print(text.write(g)); print('/' + text.pronounce(g) + '/')
    elif a.command == 'read': print(g); print('\n'.join(f'  {text.word(t):14s} {t:16s} {meaning(t, a.spanish)}' for t in g.split() if t not in text.PUN))
    elif a.command == 'parse':
        for s in G.sentences(g): n, t = G.parse(s); print(f'«{text.write(" ".join(s))}»: {n} structure(s) before the attachment rule; official reading:'); print(G.tree(t))
    elif a.command == 'measure': W = text.spoken_words(g); print(len(W), 'words,', sum(F.count_syllables(w) for w, _ in W), 'syllables,', sum(len(w) for w, _ in W), 'letters')
    elif a.command == 'draw':
        from .script import codec, drawing
        t = text.write(g); v = codec.validate(t)
        if v: print('\n'.join(v), file=sys.stderr); return 1
        svg = os.path.splitext(a.output)[0] + '.svg'; open(svg, 'w', encoding='utf8').write(drawing.svg(drawing.block(t, a.width, a.wide), 8, titulo=t))
        if a.output.endswith('.png'): drawing.to_png(svg, a.output)
        print(a.output)
    return 0


if __name__ == '__main__': sys.exit(main())
