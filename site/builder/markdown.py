"""The small part of Markdown that the official documents use: headings, paragraphs, lists, tables, quotes, code, images, links, bold, italic, strike.
A block that begins with an HTML tag passes through. Private characters mark what is Kaisu, so that the page can say it aloud (see docs.py)."""
import html, re
K0, K1, N0, N1 = '\ue000', '\ue001', '\ue002', '\ue003'          # Kaisu text … ; text that must not be said (a mistake)
def slug(t): return re.sub(r'\s', '-', re.sub(r'[^\w\s-]', '', re.sub(r'[\ue000-\ue003*`]', '', t).strip().lower()))
def inline(t, link, kaisu):
    keep = []
    def hold(s): keep.append(s); return f'\ue010{len(keep) - 1}\ue011'
    t = re.sub(r'`([^`]+)`', lambda m: hold('<code>' + html.escape(m[1], quote=False) + '</code>'), t)
    t = re.sub(r'<(br|/?(?:kbd|sub|sup|small|strong|em|abbr|span|a|b|i|time|mark)\b[^>]*)>', lambda m: hold(f'<{m[1]}>'), t); t = html.escape(t, quote=False)
    t = re.sub(K0 + '(.*?)' + K1, lambda m: hold(kaisu(html.unescape(m[1]), True)), t); t = re.sub(N0 + '(.*?)' + N1, lambda m: hold(kaisu(html.unescape(m[1]), False)), t)
    t = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', lambda m: hold(link(m[2], m[1], True)), t)
    def a(m):
        h = link(m[2], m[1], False); return hold(h[0]) + m[1] + hold(h[1])
    t = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', a, t); t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t); t = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<em>\1</em>', t); t = re.sub(r'~~(.+?)~~', r'<s>\1</s>', t)
    for _ in range(4): t = re.sub('\ue010(\\d+)\ue011', lambda m: keep[int(m[1])], t)
    return t
def cells(r): return [c.strip().replace('\ue020', '|') for c in r.strip().replace('\\|', '\ue020').strip('|').split('|')]
def table(R, f):
    head, align = cells(R[0]), cells(R[1]); st = [' class="n"' if a.endswith(':') and not a.startswith(':') else '' for a in align]; o = ['<div class="table" tabindex="0" role="group" aria-label="Tabla"><table>']
    if any(head): o.append('<thead><tr>' + ''.join(f'<th scope="col"{s}>{f(c)}</th>' if c else '<td></td>' for c, s in zip(head, st)) + '</tr></thead>')
    o.append('<tbody>'); first = not head[0] and any(head)
    for r in R[2:]:
        c = cells(r); c += [''] * (len(st) - len(c)); o.append('<tr>' + ''.join((f'<th scope="row"{s}>{f(x)}</th>' if first and i == 0 else f'<td{s}>{f(x)}</td>') for i, (x, s) in enumerate(zip(c, st))) + '</tr>')
    return '\n'.join(o + ['</tbody></table></div>'])
def render(src, link, kaisu, shift=0, ids=None):
    """Markdown -> HTML. `shift` lowers the headings; `ids` collects {id: (level, title)}"""
    f = lambda t: inline(t, link, kaisu); L = src.split('\n'); o = []; i = 0
    def block(x): return render('\n'.join(x), link, kaisu, shift, ids)
    while i < len(L):
        l = L[i]
        if not l.strip(): i += 1; continue
        if l.startswith('```'):
            j = i + 1
            while j < len(L) and not L[j].startswith('```'): j += 1
            o.append('<pre tabindex="0"><code>' + html.escape('\n'.join(L[i + 1:j]), quote=False) + '</code></pre>'); i = j + 1; continue
        if re.match(r'<[a-zA-Z/!]', l) and not re.match(r'<(br|kbd|a|b|i|em|strong|span|code|small|time)\b', l):
            j = i
            while j < len(L) and L[j].strip(): j += 1
            o.append('\n'.join(L[i:j])); i = j; continue
        m = re.match(r'(#{1,6})\s+(.*)', l)
        if m:
            n, t = len(m[1]), m[2]; s = slug(t); k = s; c = 1
            while ids is not None and k in ids: k = f'{s}-{c}'; c += 1
            if ids is not None: ids[k] = (n, t)
            h = min(6, n + shift); o.append(f'<h{h} id="{k}">{f(t)}</h{h}>'); i += 1; continue
        if l.startswith('|') and i + 1 < len(L) and re.match(r'\|[\s:|-]+\|?\s*$', L[i + 1]):
            j = i
            while j < len(L) and L[j].startswith('|'): j += 1
            o.append(table(L[i:j], f)); i = j; continue
        if l.startswith('>'):
            j = i; q = []
            while j < len(L) and L[j].startswith('>'): q.append(L[j][1:].lstrip() if L[j][1:2] != ' ' else L[j][2:]); j += 1
            o.append('<blockquote>' + block(q) + '</blockquote>'); i = j; continue
        m = re.match(r'([-*]|\d+\.)\s+', l)
        if m:
            tag = 'ol' if m[1][0].isdigit() else 'ul'; items = []; j = i
            while j < len(L):
                if re.match(r'([-*]|\d+\.)\s+', L[j]) and (L[j][0].isdigit() == (tag == 'ol')): items.append([re.sub(r'^([-*]|\d+\.)\s+', '', L[j])]); j += 1
                elif L[j].startswith('  ') and L[j].strip(): items[-1].append(re.sub(r'^ {2,3}', '', L[j])); j += 1
                elif not L[j].strip() and j + 1 < len(L) and (re.match(r'([-*]|\d+\.)\s+', L[j + 1]) and L[j + 1][0].isdigit() == (tag == 'ol') or L[j + 1].startswith('  ')): items[-1].append(''); j += 1
                else: break
            def item(x):
                while x and not x[-1]: x.pop()
                k = next((n for n, y in enumerate(x) if n and (re.match(r'([-*]|\d+\.)\s', y) or not y or y.startswith(('|', '```')))), len(x)); return '<li>' + f('<br>'.join(x[:k])) + (block(x[k:]) if k < len(x) else '') + '</li>'
            o.append(f'<{tag}>' + ''.join(item(x) for x in items) + f'</{tag}>'); i = j; continue
        j = i
        while j < len(L) and L[j].strip() and not (j > i and re.match(r'(#{1,6}\s|\||>|```|([-*]|\d+\.)\s)', L[j])): j += 1
        o.append('<p>' + f(' '.join(x.strip() for x in L[i:j])) + '</p>'); i = j
    return '\n'.join(o)
def sections(src):
    """[(level, title, text)] of the headings 1 to 3, in order; what comes before a heading belongs to the one above"""
    o = []; code = False
    for l in src.split('\n'):
        if l.startswith('```'): code = not code
        m = not code and re.match(r'(#{1,3})\s+(.*)', l)
        if m: o.append([len(m[1]), m[2], []])
        elif o: o[-1][2].append(l)
    return [(a, b, '\n'.join(c)) for a, b, c in o]
