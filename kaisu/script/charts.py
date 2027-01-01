"""Charts of the column script 2.0. The signs always come from script-assets/spec/glyphs.json; only labels and guides are added."""
import os
from xml.sax.saxutils import escape
from . import glyphs as G, drawing as B, codec
from .. import text, phonology as F
AZ, NA, VE, GR, CL, TI = '#1d5fa6', '#b4490b', '#1f7a4d', '#5b5f66', '#e3e6ea', B.TINTA
EN = dict(p='gate', t='hammer', k='wedge', b='closed gate', d='hammer with base', g='closed wedge', m='rails', n='cross', l='post', j='high corner', w='high wave', h='bar', c='arc', s='diamond (inside words)', i='corner', e='fork', a='ramp', o='loop', u='wave', ai='ramp with base', au='ramp with roof', oi='post and ring')
class Lamina:
    def __init__(s, ancho, titulo, bajada, l): s.w = ancho; s.o = []; s.l = l; s.y = 0; s.txt(60, 78, titulo, 42, peso=700); s.txt(60, 118, bajada, 23, GR)
    def t(s, es, en): return es if s.l == 'es' else en
    def txt(s, x, y, t, tam=24, color=TI, ancla='start', peso=400):
        s.o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="Liberation Sans, Arial, sans-serif" font-size="{tam}" fill="{color}" text-anchor="{ancla}" font-weight="{peso}">{escape(t)}</text>'); s.y = max(s.y, y + 10)
    def caja(s, c, x, y, k, color=TI): s.o.append(B.a_svg(c, x, y + .5 * k, k, color)); s.y = max(s.y, y + (c.aba + .5) * k); return x + c.ancho * k
    def marco(s, x, y, w, h): s.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="none" stroke="{CL}" stroke-width="2"/>'); s.y = max(s.y, y + h)
    def sec(s, y, t): s.o.append(f'<line x1="60" y1="{y - 38}" x2="{s.w - 60}" y2="{y - 38}" stroke="{CL}" stroke-width="2"/>'); s.txt(60, y, t, 29, peso=700)
    def svg(s): h = s.y + 50; return f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.w}" height="{h:.0f}" viewBox="0 0 {s.w} {h:.0f}"><rect width="100%" height="100%" fill="#fff"/>{"".join(s.o)}</svg>'
def color(x):
    """a syllable with blue consonant, orange vowel, green glide and final"""
    c, g, v, f = F.parts(x); q = B.sil(x); n = len(G.D['consonantes'][c]['trazos']); m = n + len(G.D['vocales'][v]['trazos']); q.ops = [o[:6] + ((AZ if i < n else NA if i < m else VE),) for i, o in enumerate(q.ops)]; return q
def lin(t): return B.linea(codec.signs(t), B.metrica(False))
def inventario(l):
    p = Lamina(1600, *(('1 · Los signos', 'Una sílaba es una columna: la consonante arriba y la vocal abajo. Lo que se añade va a la derecha.') if l == 'es' else ('1 · The signs', 'A syllable is one column: consonant on top, vowel below. Anything extra goes on the right.')), l)
    y = 190; p.sec(y, p.t('Consonantes: mitad de arriba', 'Consonants: upper half')); k = 17
    for i, c in enumerate(G.CONS):
        x = 60 + (i % 7) * 212; Y = y + 22 + (i // 7) * 196; p.marco(x, Y, 198, 182); p.caja(B.de_signo(G.componente(c), AZ), x + 64, Y + 22, k); p.txt(x + 99, Y + 134, c, 36, ancla='middle', peso=700); p.txt(x + 99, Y + 166, G.D['consonantes'][c]['apodo'] if l == 'es' and c != 's' else 'rombo (solo interna)' if l == 'es' else EN[c], 18, GR, 'middle')
    y = 660; p.sec(y, p.t('Vocales y diptongos: mitad de abajo', 'Vowels and diphthongs: lower half'))
    for i, v in enumerate(G.VOC):
        x = 60 + i * 186; p.marco(x, y + 22, 174, 170); p.caja(B.de_signo(G.componente(v), NA), x + 52, y + 22 - 52, k); p.txt(x + 87, y + 148, v, 36, ancla='middle', peso=700); p.txt(x + 87, y + 180, G.D['vocales'][v]['apodo'] if l == 'es' else EN[v], 18, GR, 'middle')
    y = 920; p.sec(y, p.t('A la derecha: arriba, la deslizante; abajo, la consonante final', 'On the right: glide on top, final consonant below')); k = 15; x = 60
    for s, es, en in (('pja', 'j: poste arriba', 'j: post, top'), ('twa', 'w: raya arriba', 'w: bar, top'), ('tal', 'l: poste abajo', 'l: post, bottom'), ('tan', 'n: raya abajo', 'n: bar, bottom'), ('tak', 'k: gancho abajo', 'k: hook, bottom'), ('pjan', 'dos a la vez', 'both at once'), ('kain', 'diptongo + n', 'diphthong + n')):
        p.caja(color(s), x + 40, y + 40, k); p.txt(x + 90, y + 205, s, 30, ancla='middle', peso=700); p.txt(x + 90, y + 236, p.t(es, en), 19, GR, 'middle'); x += 212
    y = 1230; p.sec(y, p.t('Cifras y puntuación', 'Digits and punctuation')); k = 12; p.caja(lin('0123456789'), 70, y + 30, k); x = 790
    for s, t in ((',', ','), ('.', '.'), ('?', '?'), ('!', '!'), (':', ':'), ('…', '…'), ('«', '«'), ('»', '»'), ('(', '('), (')', ')'), ('-', '-'), ('nom', 'A-Z')): c = B.pun(s); p.caja(c, x, y + 30, k); p.txt(x + c.ancho * k / 2, y + 160, t, 24, GR, 'middle'); x += c.ancho * k + 36
    return p
def textos(l):
    p = Lamina(1600, *(('2 · Palabras y oraciones', 'Cada palabra va separada por un espacio. Un nombre empieza con una raya alta; un compuesto lleva guion.') if l == 'es' else ('2 · Words and sentences', 'Words are separated by a space. A name opens with a tall bar; a compound has a hyphen.')), l); Y = 150; k = 9.5
    for g, es, en in (('MI want water .', 'Quiero agua.', 'I want water.'), ('TI hear MO q ?', '¿Me oyes?', 'Do you hear me?'), ('=Ana LA give LO book about animal-sea .', 'Ana le dio un libro sobre animales del mar.', 'Ana gave him a book about sea animals.'), ('MI want friend MO go city , but LI no can .', 'Quiero que mi amigo vaya a la ciudad, pero no puede.', 'I want my friend to go to the city, but he cannot.'), ('book CO MA read , LI good .', 'El libro que leí es bueno.', 'The book that I read is good.'), ('year thousand nine hundred six', 'el año mil novecientos seis', 'the year nineteen hundred and six')):
        t = text.write(g); p.caja(lin(t), 70, Y, k); p.txt(70, Y + 116, t, 27, peso=700); p.txt(70, Y + 148, p.t(es, en), 23, GR); Y += 192
    return p
def generate(dest):
    os.makedirs(dest, exist_ok=True)
    for l in ('es', 'en'):
        for n, f in (('1-signs', inventario), ('2-sentences', textos)):
            r = os.path.join(dest, f'{n}-{l}'); open(r + '.svg', 'w', encoding='utf8').write(f(l).svg()); B.to_png(r + '.svg', r + '.png')
