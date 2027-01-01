"""Official parser. It returns every structure that the grammar allows and, among them, the official reading:
  each phrase belongs to the last thing left open; a comma, or the closing word (closer, «wise») in speech, closes it.
It works on glosses: root identifiers, the person and tense grid in capitals (MI, LA, CO…), names with «=». Rules: docs/en/grammar.md and rules/rules.json."""
import functools, re
from .lexicon import roots, head
from .numbers import read as leer_numero, C as CIFRAS

SUJ = {p + v for p in 'MTLDG' for v in 'IAUE'}; LIG = {'LI', 'LA', 'LU', 'LE'}; PRO = {p + 'O' for p in 'MTLDG'}; REL = {'CI', 'CA', 'CU', 'CE'}
REJ = SUJ | PRO | REL | {'CO'}
DEGREE = {'more', 'less', 'most', 'much', 'few', 'too', 'enough', 'nearly'}
SIEMPRE_CON = {'like', 'if', 'because', 'so', 'while', 'until'}      # link words that never stand alone
FOCO = {'only', 'even', 'also'}
FIN = set('.?!:;')
CON_NOMBRE = {'ORACION', 'CL', 'PRED', 'RELATIVA'}

class GlossError(ValueError): pass

def _tok(t):
    if t in (',', 'closer'): return ('cierre', t, '', '', t)
    if t == '"Q"': return ('T', t, '', 'cita', t)
    if t in REJ: return ('rej', t, '', '', t)
    if t[0] == '=': return ('nom', t, '', '', t)
    n = head(t)
    if n[0] == '=': return ('nom', t, '', '', t)
    R = roots()
    for u in t.split('-'):
        if u[0] != '=' and u not in R: raise GlossError(f'«{u}» is not in the dictionary')
    r = R[n]; m = r['frame']
    if '-' in t and r['class'] == 'E': m = m.replace('d', 't') if 'd' in m else m
    return ('T' if '-' in t and r['class'] == 'N' else r['class'], t, m, r['field'], n)

def _mas(d, e, c, a):
    if e in d: d[e] = (d[e][0] + c, d[e][1])
    else: d[e] = (c, a)

class Parser:
    def __init__(s, glosa):
        s.t = [_tok(x) for x in glosa]; s.n = len(s.t); s.m = {}
    def cl(s, i): return s.t[i][0] if i < s.n else None
    def w(s, i): return s.t[i][1] if i < s.n else None
    def mk(s, i): return s.t[i][2] if i < s.n else ''
    def hoja(s, i, et): return {i + 1: (1, (et, s.w(i)))}
    def __call__(s, nombre, i, *x):
        k = (nombre, i, x)
        if k not in s.m:
            s.m[k] = {}; r = getattr(s, '_' + nombre)(i, *x)
            s.m[k] = {e: (c, (nombre, a) if nombre in CON_NOMBRE and a[0] != nombre else a) for e, (c, a) in r.items()}
        return s.m[k]
    def sec(s, i, *ps):
        """a sequence; with the same end, the split that gives most to the first part wins (what is near keeps what follows)"""
        est = {i: (1, ())}
        for p in ps:
            nue = {}
            for e in sorted(est, reverse=True):
                c, a = est[e]
                for e2, (c2, a2) in sorted((p(e) if callable(p) else s(p, e)).items(), reverse=True): _mas(nue, e2, c * c2, a + (a2,))
            est = nue
        return {e: (c, a if len(a) != 1 else a[0]) for e, (c, a) in est.items()}
    def alt(s, *rs):
        o = {}
        for r in rs:
            for e, (c, a) in r.items(): _mas(o, e, c, a)
        return o
    def opc(s, p):
        """optional p: first with p"""
        return lambda i: s.alt(p(i) if callable(p) else s(p, i), {i: (1, ('-',))})
    def si(s, i, c, et): return s.hoja(i, et) if c else {}

    # ---------- sentence
    def _ORACION(s, i):
        r = s.sec(i, s.opc('coord'), 'cadena'); o = {}
        for e, (c, a) in r.items():
            _mas(o, e, c, a)
            if s.w(e) == 'q': _mas(o, e + 1, c, ('pregunta', a))
        return o
    def _coord(s, i): return s.si(i, s.cl(i) == 'C', 'une')
    def _cierre(s, i): return s.si(i, s.cl(i) == 'cierre', 'cierra')
    def _cadena(s, i):
        u = s('UNIDAD', i); o = dict(u)
        for e, (c, a) in sorted(u.items(), reverse=True):
            x = e; cie = s.cl(x) == 'cierre'
            if cie: x += 1
            y = x + 1 if s.cl(x) == 'C' else x
            if y == e or y >= s.n: continue
            if not cie and s.w(y) not in SUJ: continue                      # without a comma, a joining word links sentences only before a subject pronoun
            if cie and y == x and a[0] == 'fragmento' and (a[1][0] in ('FP', 'circ', 'interj') or s.w(y) in LIG): continue
            for e2, (c2, a2) in s('cadena', y).items(): _mas(o, e2, c * c2, ('sigue', a, a2))
        return o
    def _UNIDAD(s, i):
        b = s.sec(i, 'ajustes', 'clausula'); pend = dict(b)
        while pend:                                                    # comma + phrase: what is inside is closed and the phrase returns to the sentence
            nue = {}
            for e, (c, a) in pend.items():
                if s.cl(e) == 'cierre':
                    for e2, (c2, a2) in s('frases', e + 1).items(): e2 > e + 1 and _mas(nue, e2, c * c2, ('aparte', a, a2))
            for e, (c, a) in nue.items(): _mas(b, e, c, a)
            pend = nue
        o = s.alt(b, s('fragmento', i))
        if s.cl(i) == 'I' and s.cl(i + 1) == 'cierre':
            for e, (c, a) in s('FN', i + 2, '').items(): _mas(o, e, c, ('fragmento', ('interj', s.w(i)), a))
        return o
    def _ajustes(s, i):
        o = {i: (1, ('-',))}
        for e, (c, a) in s('ajuste', i).items():
            e1 = e + 1 if s.cl(e) == 'cierre' else e
            if e1 >= s.n: continue
            if a[0] == 'FN' and e1 == e and (s.w(e) not in SUJ or s.w(e) in LIG): continue   # a bare time word needs a comma unless a subject pronoun follows
            for e2, (c2, a2) in s('ajustes', e1).items(): _mas(o, e2, c * c2, ('ajuste', a, a2) if a2 != ('-',) else ('ajuste', a))
        return o
    def _ajuste(s, i):
        o = s.alt(s('FP', i), s('circ', i), s.si(i, s.cl(i) == 'I' or (s.w(i) == 'no' and s.cl(i + 1) in ('cierre', None)), 'interj'))
        if s.cl(i) == 'T' and s.t[i][3] == 'time': o = s.alt(o, s('FN1', i))
        return o
    def _circ(s, i): return s.si(i, s.cl(i) == 'D', 'circ')
    def _fragmento(s, i):
        o = s.alt(s('FN', i, 's'), s('FC', i), s('ajuste', i) if s.cl(i) != 'T' else {})
        return {e: (c, ('fragmento', a)) for e, (c, a) in o.items()}

    # ---------- clause
    def _clausula(s, i): return s.alt(s('CL', i), s('orden', i), s('deseo', i))
    def _CL(s, i):
        if s.w(i) in SUJ: return s.sec(i, lambda k: s.hoja(k, 'sujeto'), 'PRED')
        if s.w(i) in PRO and s.w(i + 1) in LIG: return {}                 # «mo li»: the subject is only said with mi, ma, mu, me
        return s.alt(s.sec(i, lambda k: s('FN', k, 'ns'), 'nexo', 'PRED'), s.sec(i, 'sujcorto', 'predcorto'))
    def _nexo(s, i): return s.si(i, s.w(i) in LIG, 'nexo')
    def _sujcorto(s, i):
        """a subject that allows li to be left out: a simple noun, without «of» or a relative"""
        if s.cl(i) == 'E': return {}
        return {e: (c, ('sujeto', a)) for e, (c, a) in s('FN', i, 'c').items()}
    def _predcorto(s, i):
        j = i
        while s.cl(j) == 'A' or s.w(j) == 'now': j += 1
        return s('PRED', i) if s.cl(j) == 'E' else {}
    def _orden(s, i): return {e: (c, ('orden', a)) for e, (c, a) in s.sec(i, 'advs', 'VP').items()}
    def _VP(s, i): return s('FV', i) if s.cl(i) == 'E' else s('causa', i) if s.cl(i) == 'Q' else {}
    def _causa(s, i):
        """a quality with an object: make something so"""
        return s.sec(i, 'FC', lambda k: s('FN', k, ''), 'frases')
    def _deseo(s, i): return {e: (c, ('deseo', a)) for e, (c, a) in s.sec(i, lambda k: s.si(k, s.w(k) in PRO, 'sujeto'), 'advs', 'pred1').items()} if s.w(i) in PRO else {}
    def _advs(s, i):
        j = i; a = ()
        while s.cl(j) in ('A', 'X') or s.w(j) == 'now': a += (s.w(j),); j += 1
        return {j: (1, ('adv',) + a if a else ('-',))}
    def _PRED(s, i):
        o = s.sec(i, 'advs', 'pred1'); r = dict(o)
        for e, (c, a) in o.items():
            if s.cl(e) == 'C':
                if s.cl(e + 1) in ('T', 'nom', 'K', 'N', 'W', 'rej', 'P', 'D'): continue
                for e2, (c2, a2) in s('PRED', e + 1).items(): _mas(r, e2, c * c2, ('y', a, a2))
        return r
    def _pred1(s, i):
        c = s.cl(i)
        if c == 'E': return s('FV', i)
        if c == 'Q': return s('predcual', i)
        if c == 'P': return s.sec(i, 'FP', 'frases')
        if s.w(i) == 'of': return s.sec(i, lambda k: {e: (c, ('de', a)) for e, (c, a) in s('FN1', k + 1, 'n').items()}, 'frases')
        if c == 'D': return s.sec(i, 'circ', 'frases')
        if s.w(i) in DEGREE: return s.sec(i, 'FC0', 'frases')
        return s.sec(i, lambda k: s('FN', k, ''), 'frases')
    def _predcual(s, i):
        q = s('FC', i); m = s.mk(i); o = s.sec(i, 'FC', 'frases')
        for e, (c, a) in q.items():
            x = {}
            if 'c' in m: x = s.alt(x, s('contenido', e))
            if 'v' in m: x = s.alt(x, s.sec(e, 'advs', 'VP'))
            if s.cl(e) not in ('E',): x = s.alt(x, s.sec(e, lambda k: s('FN', k, ''), 'frases') if e == i + 1 or s.cl(e) == 'T' else {})
            for e2, (c2, a2) in x.items(): _mas(o, e2, c * c2, ('cualidad+', a, a2))
        return o
    def _frases(s, i):
        o = {i: (1, ('-',))}
        for e, (c, a) in s.alt(s('FP', i), s('circ', i)).items():
            for e2, (c2, a2) in s('frases', e).items(): _mas(o, e2, c * c2, ('frases', a) if a2 == ('-',) else ('frases', a) + a2[1:])
        return o

    # ---------- verb phrase
    def _FV(s, i):
        if s.cl(i) != 'E': return {}
        m = s.mk(i); v = ('verbo', s.w(i)); o = {}
        ini = {i + 1: (1, ('-',))}
        if 'b' not in m:
            for e, (c, a) in s('FC', i + 1).items(): ini[e] = (c, ('modo', a))
        g = i + 1 + (s.w(i + 1) in FOCO)
        if s.w(g) in DEGREE:
            ini.update({e: (c, ('modo', a) + (('foco', s.w(i + 1)),) * (g - i - 1)) for e, (c, a) in s('FC0', g).items()})
            if 'b' not in m or 'v' in m: ini.pop(i + 1, None)      # a degree right after the event always belongs to the event
        for e, (c, mo) in sorted(ini.items()):
            if 'v' in m and mo != ('-',) and s.cl(i + 1) == 'Q' and (s.cl(e) in ('T', 'nom', 'K', 'N', 'W') or s.w(e) in PRO): continue   # «want clean house»: the quality goes with the thing
            for e2, (c2, a2) in s('args', e, m).items():
                for e3, (c3, a3) in s('frases', e2).items(): _mas(o, e3, c * c2 * c3, ('FV', v) + tuple(x for x in (mo, a2, a3) if x != ('-',)))
        return o
    def _args(s, i, m):
        o = {}
        if 'c' in m: o = s.alt(o, s('contenido', i), s.si(i, s.cl(i) == 'I' or s.w(i) == 'no' and s.cl(i + 1) in (None, 'cierre'), 'dicho'))
        if 'w' in m: o = s.alt(o, s('efecto', i))
        if 'v' in m: o = s.alt(o, s.sec(i, 'advs', 'VP'))
        if 'm' in m: o = s.alt(o, s('VP', i))
        if 'b' in m and s.cl(i) == 'Q': o = s.alt(o, s('predcual', i))
        if 'd' in m and (s.w(i) in PRO or s.cl(i) in ('nom', 'W')):
            k = i + 1
            while s.cl(i) == 'nom' and s.cl(k) == 'nom': k += 1
            x = {}
            if 'c' in m: x = s.alt(x, s('contenido', k))
            if 'v' in m: x = s.alt(x, s.sec(k, 'advs', 'VP'))
            x = s.alt(x, s('FN', k, 'n' if 'v' not in m else '') if s.w(k) not in PRO else {})
            o = s.alt(o, {e: (c, ('receptor', s.w(i), a)) for e, (c, a) in x.items()})
        if 'd' in m and 'c' in m and s.w(i) == 'to':
            for e, (c, a) in s('FN1', i + 1, '').items():
                for e2, (c2, a2) in s('contenido', e).items(): _mas(o, e2, c * c2, ('receptor', a, a2))
        if set(m) & set('tidbm') - (set('b') if 'v' in m else set()) and (not ('v' in m or 'm' in m) or s.cl(i) != 'E' or s.w(i + 1) == 'of'): o = s.alt(o, s('FN', i, 'n'))
        return s.alt(o, {i: (1, ('-',))})
    def _contenido(s, i):
        r = s.alt(s.sec(i, 'ajustesin', 'CL'), s.sec(i, 'circ', 'advs', 'VP') if s.cl(i) == 'D' and 'q' in s.mk(i) else {}, s('circ', i) if 'q' in s.mk(i) and s.cl(i) == 'D' and s.cl(i + 1) in (None, 'cierre') else {}); o = {e: (c, ('contenido', a)) for e, (c, a) in r.items()}
        if s.w(i) == 'if': o = s.alt(o, {e: (c, ('si', a)) for e, (c, a) in s('CL', i + 1).items()})
        for e, (c, a) in list(o.items()):
            if s.cl(e) == 'C' and (s.w(e + 1) == 'if' or 'q' in s.mk(e + 1)):
                for e2, (c2, a2) in s('contenido', e + 1).items(): _mas(o, e2, c * c2, ('y', a, a2))
        return o
    def _ajustesin(s, i):
        o = {i: (1, ('-',))}
        for e, (c, a) in s.alt(s('circ', i), s('FP', i) if s.w(i) == 'if' or s.cl(i) == 'P' else {}).items():
            e1 = e + 1 if s.cl(e) == 'cierre' else e
            _mas(o, e1, c, ('ajuste', a))
        return o
    def _efecto(s, i):
        """clause of effect or wish: «LO go», «friend go», «house LI clean»"""
        if s.w(i) in PRO: r = s.sec(i, lambda k: s.hoja(k, 'sujeto'), 'advs', 'pred1')
        elif s.w(i) in SUJ: return {}
        else: r = s('CL', i)
        return {e: (c, ('efecto', a)) for e, (c, a) in r.items()}

    # ---------- noun phrase
    def _FN(s, i, modo='n'):
        """mode: 'f' an event keeps its object (after a link word); 'n' an event is a noun; without them no event is allowed.
        'c' short, without «of», phrase or relative (subject without li); 's' subject: link phrases stay in it"""
        u = s('FN1', i, modo); o = dict(u)
        for e, (c, a) in u.items():
            if s.cl(e) == 'C':
                for e2, (c2, a2) in s('FN', e + 1, modo).items(): _mas(o, e2, c * c2, ('y', a, a2))
            elif s.w(e) == ',' and 'c' not in modo:
                for e2, (c2, a2) in s('lista', e + 1, modo).items(): _mas(o, e2, c * c2, ('y', a, a2))
        return o
    def _lista(s, i, modo):
        o = {}
        for e, (c, a) in s('FN1', i, modo).items():
            x = e + 1 if s.w(e) == ',' else e
            if s.cl(x) == 'C':
                for e2, (c2, a2) in s('FN1', x + 1, modo).items(): _mas(o, e2, c * c2, ('y', a, a2))
            if x > e:
                for e2, (c2, a2) in s('lista', x, modo).items(): _mas(o, e2, c * c2, ('y', a, a2))
        return o
    def _FN1(s, i, modo='n'):
        c, w = s.cl(i), s.w(i); corto = 'c' in modo
        if w in FOCO or (w == 'no' and i and s.cl(i - 1) in ('C', 'cierre')):
            return {e: (k, ('foco', w, a)) for e, (k, a) in s('FN1', i + 1, modo).items()}
        if w in PRO: n = {i + 1: (1, ('pron', w))}; return n if corto else s.cola(n, modo)
        if w == 'name_mark':                                              # the mark introduces a name or quoted words, up to the closing word
            if i + 1 >= s.n: return {}
            o = {i + 2: (1, ('nombre', s.w(i + 1)))}; f = next((k for k in range(i + 2, s.n) if s.w(k) == 'closer'), None)
            if f: o[f + 1] = (1, ('nombre',) + tuple(s.w(k) for k in range(i + 1, f)))
            return o
        if c == 'E':
            if 'f' in modo and s.w(i + 1) != 'of': return {e: (k, ('evento', a)) for e, (k, a) in s.sec(i, 'advs', 'VP').items()}
            if 'n' not in modo and 'f' not in modo: return {}
            n = s.hoja(i, 'nucleo')
        elif c == 'Q': return s('causa', i) if 'f' in modo else {}
        elif c == 'A' or w == 'no': return {e: (k, ('evento', a)) for e, (k, a) in s.sec(i, 'advs', 'VP').items()} if 'f' in modo else {}
        elif c == 'N' or w == 'nth': n = s('numero', i)
        elif c == 'nom': n = s.hoja(i, 'nombre')
        elif c in ('T', 'K', 'W'): n = s.hoja(i, 'nucleo')
        else: return {}
        o = {}
        for e, (k, a) in n.items():
            for e2, (k2, a2) in (s('mods', e) if c not in ('K', 'N') or s.cl(e) not in ('T', 'nom') and s.w(e) not in PRO else {e: (1, ('-',))}).items():   # quantities, pointers and numbers follow the thing
                _mas(o, e2, k * k2, ('FN', a) + (a2[1:] if a2 != ('-',) else ()))
            if c == 'E' and s.cl(e) == 'E':
                for e2, (k2, a2) in s('FN1', e, 'nc').items(): _mas(o, e2, k * k2, ('FN', a, ('de qué', a2)))
        return o if corto else s.cola(o, modo)
    def cola(s, n, modo):
        o = dict(n)
        for e, (c, a) in n.items():
            for e2, (c2, a2) in s('colas', e, 's' in modo).items():
                if e2 > e: _mas(o, e2, c * c2, a + a2[1:] if a[0] == 'FN' else ('FN', a) + a2[1:])
        return o
    def _colas(s, i, suj):
        o = {i: (1, ('colas',))}; r = {}
        if s.w(i) == 'of':
            for e, (c, a) in s('FN1', i + 1, 'n').items(): _mas(r, e, c, ('de', a))
        elif s.w(i) in REL | {'CO'}: r = s('RELATIVA', i)
        elif suj and s.cl(i) in ('P', 'D'): r = s.alt(s('FP', i), s('circ', i))
        for e, (c, a) in r.items():
            for e1 in ([e, e + 1] if s.cl(e) == 'cierre' and e + 1 < s.n else [e]):
                if e1 > e and not s.cierra_ok(e1): continue
                for e2, (c2, a2) in s('colas', e1, suj).items(): _mas(o, e2, c * c2, ('colas', a) + a2[1:])
        return o
    def cierra_ok(s, j): return s.w(j) in LIG or s.cl(j) in ('E', 'A', 'P', 'D', 'C') or s.w(j) in ('of', 'CO') or s.w(j) in REL
    def _RELATIVA(s, i):
        if s.w(i) == 'CO': return s.sec(i + 1, 'ajustesin', 'CL')
        return s.sec(i, lambda k: s.hoja(k, 'rel'), 'PRED')
    def _mods(s, i):
        o = {i: (1, ('-',))}
        for e, (c, a) in s('mod', i).items():
            for e2, (c2, a2) in s('mods', e).items(): _mas(o, e2, c * c2, ('mods', a) + (a2[1:] if a2 != ('-',) else ()))
        return o
    def _mod(s, i):
        c, w = s.cl(i), s.w(i)
        if c == 'T' or c == 'nom': return s.hoja(i, 'mod')
        if w in PRO: return s.hoja(i, 'dueño')
        if c == 'Q': return s('FC', i)
        if c == 'N' or w == 'nth': return s('numero', i)
        if c == 'K': return s('FC0', i)
        if c == 'W': return s.hoja(i, 'cual')
        if w == 'no' : return s.hoja(i, 'ninguno')
        return {}
    def _numero(s, i):
        j = i + 1 if s.w(i) == 'nth' else i; k = j
        while s.cl(k) == 'N' and s.w(k) != 'nth': k += 1
        p = [s.w(x) for x in range(j, k)]
        if not p: return {}
        if len(p) > 1 and not all(x in CIFRAS for x in p):                # a series of single digits is a code
            try: leer_numero(p)
            except (ValueError, KeyError): return {}
        return {k: (1, ('numero',) + tuple(s.w(x) for x in range(i, k)))}
    def _FC(s, i):
        """a quality with its degree"""
        if s.cl(i) != 'Q': return {}
        j = i + 1
        while s.w(j) in DEGREE: j += 1
        b = ('cualidad',) + tuple(s.w(k) for k in range(i, j)); r = s.comparado(j, b)
        o = dict(r)
        for e, (c, a) in r.items():
            if s.cl(e) == 'C' and s.cl(e + 1) == 'Q':
                for e2, (c2, a2) in s('FC', e + 1).items(): _mas(o, e2, c * c2, ('y', a, a2))
        return o
    def _FC0(s, i):
        if s.cl(i) != 'K': return {}
        j = i + 1
        while s.w(j) in DEGREE: j += 1
        return s.comparado(j, ('cantidad',) + tuple(s.w(k) for k in range(i, j)))
    def comparado(s, j, b):
        """«more from X»: what is compared stays attached to more or less"""
        if s.w(j - 1) in ('more', 'less') and s.w(j) == 'from':
            r = s('FN1', j + 1, 'n')
            if r: return {e: (c, b + (('que', a),)) for e, (c, a) in r.items()}
        return {j: (1, b)}

    # ---------- phrase with a link word
    def _FP(s, i):
        if s.w(i) in FOCO or (s.w(i) == 'no' and i and s.cl(i - 1) in ('C', 'cierre')): return {e: (c, ('foco', s.w(i), a)) for e, (c, a) in s.alt(s('FP', i + 1), s('circ', i + 1)).items()}
        if s.cl(i) != 'P': return {}
        m = s.mk(i); p = ('enlace', s.w(i)); r = {}
        if 'c' in m: r = s.alt(r, s('contenido', i + 1))
        if 'w' in m: r = s.alt(r, s('efecto', i + 1))
        r = s.alt(r, s('FN', i + 1, 'f'), s('FC', i + 1) if s.w(i) in ('like', 'because') else {})
        o = {e: (c, ('FP', p, a)) for e, (c, a) in r.items()}
        if s.w(i) not in SIEMPRE_CON: _mas(o, i + 1, 1, ('FP', p))
        return o

ASKING = {'q', 'what', 'who', 'where', 'when', 'why', 'how'}


class Sentence(list):
    """words of a sentence; pregunta = it ends with «?»"""
    pregunta = False


def sentences(glosa):
    """Splits a gloss into sentences; quoted or bracketed text is parsed on its own."""
    o, a, cita, pila = [], [], None, []
    for t in glosa.split():
        if t in ('"', '('):
            if t == '"' and pila and pila[-1][1] == '"':
                if a: o.append(a)
                a, _ = pila.pop(); a.append('"Q"')
            else: pila.append((a, t)); a = []
        elif t == ')':
            if a: o.append(a)
            a, _ = pila.pop()
        elif t in FIN:
            if a: o.append(a)
            if t == '?' and a: a = Sentence(a); a.pregunta = True; o[-1] = a
            a = []
        else: a.append(t)
    if a: o.append(a)
    limpio = []
    for x in o:
        pr = getattr(x, 'pregunta', False)
        while x and x[0] in (',',): x = x[1:]
        while x and x[-1] in (',',): x = x[:-1]
        x = Sentence(x); x.pregunta = pr
        if x and x != ['"Q"']: limpio.append(x)
    return limpio

def parse(toks):
    """-> (number of possible structures, official reading)"""
    if getattr(toks, 'pregunta', False) and not ASKING & {u for t in toks for u in t.split('-')}:
        return (0, None)                               # CLD-30: «?» or melody is not enough
    s = Parser(toks); r = s('ORACION', 0).get(s.n)
    return r if r else (0, None)

LABELS = {'ORACION': 'sentence', 'CL': 'clause', 'sujeto': 'subject', 'nexo': 'linking syllable', 'PRED': 'predicate', 'FV': 'event group', 'verbo': 'event', 'FN': 'thing group', 'nucleo': 'thing', 'nombre': 'name', 'pron': 'pronoun', 'numero': 'number', 'mod': 'described by',
          'dueño': 'owner', 'de': 'of', 'de qué': 'about', 'cualidad': 'quality', 'cantidad': 'quantity or pointer', 'cual': 'question', 'ninguno': 'none', 'FP': 'link phrase', 'enlace': 'link word', 'frases': 'phrases', 'circ': 'circumstance', 'adv': 'before the event',
          'modo': 'manner', 'receptor': 'receiver', 'contenido': 'content', 'efecto': 'effect', 'evento': 'event as a thing', 'orden': 'command', 'deseo': 'wish', 'pregunta': 'question', 'ajuste': 'opening', 'interj': 'interjection', 'fragmento': 'phrase without an event',
          'RELATIVA': 'relative', 'rel': 'relative word', 'y': 'joined', 'sigue': 'next sentence', 'aparte': 'after a comma', 'foco': 'highlighted', 'si': 'if', 'que': 'compared with', 'causa': 'make it so', 'cualidad+': 'quality with a complement', 'dicho': 'said', 'une': 'joins'}

def tree(a, n=0):
    """reading -> indented text"""
    if not isinstance(a, tuple): return '  ' * n + str(a) + '\n'
    if a == ('-',): return ''
    e = a[0] if isinstance(a[0], str) else None
    if e is None: return ''.join(tree(x, n) for x in a)
    e2 = LABELS.get(e, e)
    if all(not isinstance(x, tuple) for x in a): return '  ' * n + e2 + ': ' + ' '.join(map(str, a[1:])) + '\n'
    return '  ' * n + e2 + '\n' + ''.join(tree(x, n + 1) for x in a[1:])
