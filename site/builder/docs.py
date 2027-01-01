"""The official documents of docs/source, ready for the site. tools/build_docs.py writes them and checks every example; here they only change clothes:
Kaisu becomes a control that says it, and links stay inside the site."""
import html, os, re, sys
RA = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
for p in (RA, RA + '/tools'): sys.path.insert(0, p) if p not in sys.path else None
import build_docs as D
from kaisu import names, text
from . import markdown as MD, signs
REPO = 'https://github.com/jos-cab/kaisu'
K = lambda t: MD.K0 + t + MD.K1
def kaisu(t, ok=True):
    """Kaisu in running text. A word part such as `tau-` and letters alone are not said."""
    e = html.escape(t)
    if not ok: return f'<s class="k no" lang="art-x-kaisu">{e}</s>'
    return f'<span class="k" lang="art-x-kaisu" data-say="{e}">{e}</span>'
def example(g, tr='', gloss='', note='', who='', cls=''):
    """an example with everything: signs, letters, sound, meaning"""
    t = text.write(g); e = html.escape(t)
    return (f'<li class="ex {cls}" {f"data-who={who} " if who else ""}>' + (f'<span class="who" aria-hidden="true">{who}</span><span class="sr">{who}: </span>' if who else '') + f'<button class="play" type="button" data-say="{e}" aria-label="Escuchar: {e}"></button>'
        f'<div class="ex-k">{signs.svg(t)}<p class="k-line"><span class="k" lang="art-x-kaisu" data-say="{e}">{e}</span> <span class="ipa">/{html.escape(text.pronounce(g))}/</span></p></div>'
        f'<div class="ex-m"><p class="tr">{html.escape(tr)}</p>' + (f'<p class="gl">{html.escape(gloss)}</p>' if gloss else '') + (f'<p class="note">{note}</p>' if note else '') + '</div></li>')
EN = dict(listen='Listen')
def phrases(n, l):
    o = [example(r['gloss'], r[l], D.word_by_word(r['gloss'], l), MD.inline(re.sub(r'\*\*\{(\w+)\}\*\*|\{(\w+)\}', lambda m: K(text.write(m[1] or m[2])), r['note_' + l]), None, kaisu)) for r in D.rows('phrases') if r['level'] == str(n) and D.need(r['gloss'], 'phrases.tsv')]
    return '<ul class="examples">\n' + '\n'.join(o) + '\n</ul>'
def dialogues(l, h='###'):
    o = []; G = {}
    for r in D.rows('dialogues'): D.need(r['gloss'], 'dialogues.tsv'); G.setdefault(r['dialogue'], []).append(r)
    for rs in G.values():
        say = html.escape('|'.join(text.write(r['gloss']) for r in rs)); b = 'Escuchar la conversación' if l == 'es' else 'Play the conversation'
        o += [f"{h} {rs[0]['title_' + l]}", '', f'<p><button type="button" class="btn small" data-talk="{say}">{b}</button></p>', '', '<ul class="examples talk">\n' + '\n'.join(example(r['gloss'], r[l], D.word_by_word(r['gloss'], l), who=r['speaker']) for r in rs) + '\n</ul>', '']
    return '\n'.join(o)
def piece(k, x, l, f):
    if k == 'PHRASES': return phrases(x, l)
    s = D.piece(k, x, l, f)                                                                     # checks the example
    if k == 'X': return MD.N0 + text.write(x) + MD.N1
    return re.sub(r'\*\*(.+?)\*\*', lambda m: K(m[1]), s, count=1) if k in 'GTPWVN' else s
def source(key, l):
    col = 3 if l == 'es' else 1; f = f'docs/source/{l}/{D.PAGES[key][col]}.md'; return D.full(l) if key == 'full' else open(f'{RA}/{f}', encoding='utf8').read(), f
def expand(s, l, f, page):
    """tokens -> Markdown with Kaisu marked. page(key, anchor) gives the address of an official document"""
    s = s.replace('{{DIALOGUES}}', dialogues(l)); s = re.sub(r'\{\{([A-Z]+):\s*(.*?)\s*\}\}', lambda m: piece(m[1], m[2], l, f), s)
    def link(m):
        k = m[1]; label = None
        if '|' in k: k, label = k.split('|', 1)
        a = ''
        if '#' in k: k, a = k.split('#', 1)
        p = D.PAGES[k]; return f'[{label or (p[2] if l == "es" else p[0])}]({page(k, a)})'
    return re.sub(r'\[\[(.+?)\]\]', link, s)
