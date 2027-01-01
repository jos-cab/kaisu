"""Geometry of the signs. Reads script-assets/spec/glyphs.json, the source of truth, and composes syllables."""
import json, math, os
from .. import phonology as F
AQ=os.path.dirname(os.path.abspath(__file__)); RAIZ=os.path.normpath(os.path.join(AQ,'..','..'))
D=json.load(open(os.path.join(RAIZ,'script-assets','spec','glyphs.json'),encoding='utf8'))
M=D['metrica']; LADO=D['lado']
CONS=F.INITIALS+[F.INTERNAL]; VOC=F.VOWELS+F.DIPHTHONGS
SYLLABLES=F.syllables()+[F.INTERNAL+r for r in F.rimes()]      # 447 that begin a word and 26 internal ones
_SIL=set(SYLLABLES); SIMPLES=[c+v for c in F.INITIALS for v in F.VOWELS if c+v not in F.FORBIDDEN]   # the ones that serve as variables
MATE=M['eje_mates']; ALTO=M['alto_eje']; MENOR=M['escala_menor']

def segmentos(t):
    """'M..L..A..' -> [('L',p0,p1) | ('A',centre,radius,angle0,turn)]"""
    it=t.split(); i=0; cur=None; out=[]
    while i<len(it):
        c=it[i]
        if c=='M': cur=(float(it[i+1]),float(it[i+2])); i+=3
        elif c=='L':
            p=(float(it[i+1]),float(it[i+2])); out.append(('L',cur,p)); cur=p; i+=3
        elif c=='A':
            cx,cy,g=map(float,it[i+1:i+4]); r=math.hypot(cur[0]-cx,cur[1]-cy); a0=math.degrees(math.atan2(cur[1]-cy,cur[0]-cx))
            out.append(('A',(cx,cy),r,a0,g)); a=math.radians(a0+g); cur=(cx+r*math.cos(a),cy+r*math.sin(a)); i+=4
        else: raise ValueError('orden de trazo desconocida: '+c)
    return out

def punto(c,r,a): a=math.radians(a); return (c[0]+r*math.cos(a),c[1]+r*math.sin(a))

def caja(trazos,relleno=()):
    """ink limits (with thickness 1) -> x0,y0,x1,y1"""
    X=[];Y=[]
    for t in trazos:
        for s in segmentos(t):
            P=[s[1],s[2]] if s[0]=='L' else [punto(s[1],s[2],s[3]+s[4]*k/24) for k in range(25)]
            X+=[p[0]-.5 for p in P]+[p[0]+.5 for p in P]; Y+=[p[1]-.5 for p in P]+[p[1]+.5 for p in P]
    for x,y,w,h in relleno: X+=[x,x+w]; Y+=[y,y+h]
    return min(X),min(Y),max(X),max(Y)

class Signo:
    """one sign: strokes + fills; 'ancho' = ink width; 'izq' = left edge of the ink"""
    def __init__(s,clave,trazos=(),relleno=(),ancho=None):
        s.clave=clave; s.trazos=list(trazos); s.relleno=[tuple(r) for r in relleno]
        x0,y0,x1,y1=caja(s.trazos,s.relleno); s.izq=-.5 if ancho else x0; s.ancho=ancho or x1-x0
    @property
    def levantadas(s): return len(s.trazos)+len(s.relleno)   # hand strokes

def silaba(x):
    """a column (consonant above, vowel below) and, at the right, glide above and final below"""
    if x not in _SIL: raise ValueError('sílaba no permitida: %r'%x)
    c,g,v,f=F.parts(x); T=D['consonantes'][c]['trazos']+D['vocales'][v]['trazos']
    if not g and not f: return Signo(x,T,ancho=4)
    dx=4+LADO['hueco']
    L=[t for k in (g,f) if k for t in _mover(LADO[k]['trazos'],dx)]
    return Signo(x,T+L,ancho=dx+1+(1.25 if g=='w' or f in ('n','k') else 0))
def _mover(ts,dx):
    o=[]
    for t in ts:
        it=t.split(); i=0; q=[]
        while i<len(it):
            n=4 if it[i]=='A' else 3; q+=[it[i],'%g'%(float(it[i+1])+dx)]+it[i+2:i+n]; i+=n
        o.append(' '.join(q))
    return o
def _s(grupo,k,**kw): e=D[grupo][k]; return Signo(k,e.get('trazos',()),e.get('relleno',()),**kw)
def componente(k): return _s('consonantes' if k in CONS else 'vocales',k,ancho=4)
def digito(d): return _s('digitos',d,ancho=4)
def puntuacion(p): return _s('puntuacion',p)
def operador(o): return _s('signos',o)
def estado(e): return _s('estados',e)
