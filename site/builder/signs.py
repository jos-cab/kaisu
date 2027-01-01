"""The official signs as SVG, in two inks: consonants in one, vowels in the other. Geometry and spacing come from script-assets/spec/glyphs.json and
kaisu/script; nothing is drawn here. js/signs.js does the same in the browser, and tests/test_site.py checks that both give the same paths."""
import html, math
from kaisu import phonology as P
from kaisu.script import codec, glyphs as G
M, SIDE = G.M, G.LADO
n = lambda v: ('%.3f' % v).rstrip('0').rstrip('.') if '.' in '%.3f' % v else '%.3f' % v
def num(v): s = n(v); return '0' if s in ('-0', '') else s
def path(t, dx):
    """one stroke of the specification -> an SVG path"""
    o = []; cur = None
    for s in G.segmentos(t):
        if s[0] == 'L':
            if s[1] != cur: o.append(f'M{num(s[1][0] + dx)} {num(s[1][1])}')
            o.append(f'L{num(s[2][0] + dx)} {num(s[2][1])}'); cur = s[2]; continue
        _, c, r, a0, g = s; p0 = G.punto(c, r, a0); k = 2 if abs(g) > 180 else 1
        if cur is None or abs(p0[0] - cur[0]) + abs(p0[1] - cur[1]) > 1e-6: o.append(f'M{num(p0[0] + dx)} {num(p0[1])}')
        for i in range(1, k + 1): cur = G.punto(c, r, a0 + g * i / k); o.append(f'A{num(r)} {num(r)} 0 0 {1 if g > 0 else 0} {num(cur[0] + dx)} {num(cur[1])}')
    return ''.join(o)
def pieces(text):
    """[(ink, kind, data)] and the width. ink: c (consonant), v (vowel), m (mark)"""
    S = codec.signs(text); g, extra = M['hueco_silabas'], M['hueco_palabras'] - M['hueco_silabas']; x = 0; h = 0; o = []; first = True
    for s in S:
        if s == 'esp': h += extra if h else g + extra; continue
        gap = h or g; h = 0
        if s in G._SIL:
            c, gl, v, f = P.parts(s); sign = G.silaba(s); T = [('c', t) for t in G.D['consonantes'][c]['trazos']] + [('v', t) for t in G.D['vocales'][v]['trazos']]; d = 4 + SIDE['hueco']
            T += [('c', t) for k in (gl, f) if k for t in G._mover(SIDE[k]['trazos'], d)]; w = sign.ancho; left = -.5; fill = []
        else:
            sign = G.digito(s) if s.isdigit() else G.puntuacion(s); T = [('m', t) for t in sign.trazos]; w = sign.ancho; left = sign.izq; fill = sign.relleno
            if s == '-': gap = h = 1.25
            if s == 'nom': h = 1.25
        x += 0 if first else gap; first = False; dx = x - left
        o += [(k, 'd', path(t, dx)) for k, t in T] + [('m', 'r', (num(a + dx), num(b), num(c), num(e))) for a, b, c, e in fill]; x += w
    return o, x
def svg(text, cls='signs', title=None, hidden=True, extra=''):
    P_, w = pieces(text); body = ''.join(f'<path class="{k}" d="{d}"/>' if t == 'd' else f'<rect class="m" x="{d[0]}" y="{d[1]}" width="{d[2]}" height="{d[3]}"/>' for k, t, d in P_)
    a = 'aria-hidden="true"' if hidden else f'role="img" aria-label="{html.escape(title or text)}"'
    return f'<svg class="{cls}" viewBox="0 -.5 {num(w)} 7.75" style="--w:{num(w)}" {a}{extra}>{body}</svg>'
def component(k, cls='signs part'):
    """one letter alone"""
    if k in G.LADO and k != 'hueco' and k not in ('j', 'w', 'n', 'l', 'k'): raise KeyError(k)
    ink, zone = ('c', G.D['consonantes'][k]) if k in G.D['consonantes'] else ('v', G.D['vocales'][k]); y = -.5 if ink == 'c' else 4.25
    return f'<svg class="{cls}" viewBox="0 {y} 4 4" aria-hidden="true">' + ''.join(f'<path class="{ink}" d="{path(t, .5)}"/>' for t in zone['trazos']) + '</svg>'
