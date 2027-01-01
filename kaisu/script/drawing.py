"""Drawing: turns signs and technical trees into boxes of strokes and writes them as SVG. Everything comes from script-assets/spec/glyphs.json."""
import math, os, subprocess
from xml.sax.saxutils import escape
from . import glyphs as G, codec, notation as T
from .glyphs import M, MATE, MENOR
CORTO=1.4                                     # gap of the decimal point, of the thousands break and of raised signs
TINTA='#151515'; BORDE0,BORDE1=-.5,7.25          # ink of the cell: from -0.5 to 7.25
FUENTE_LATINA='/usr/share/fonts/liberation/LiberationSans-Regular.ttf'

class Caja:
    """ink width, top/bottom (ink, in cell coordinates) and drawing operations"""
    def __init__(s,ancho=0,arr=BORDE0,aba=BORDE1,ops=()): s.ancho=ancho; s.arr=arr; s.aba=aba; s.ops=list(ops)
    def poner(s,c,x,y=0,k=1):
        """pastes another box at scale k: its point (0,0) lands on (x,y)"""
        g=k**.6 if k!=1 else 1
        for o in c.ops: s.ops.append((o[0],o[1],x+k*o[2],y+k*o[3],k*o[4],o[5]*g,o[6]))
        s.ancho=max(s.ancho,x+k*c.ancho); s.arr=min(s.arr,y+k*c.arr); s.aba=max(s.aba,y+k*c.aba); return s
    def trazo(s,t,x=0,y=0,g=1,color=None):
        s.ops.append(('t',t,x,y,1,g,color)); return s
    def pinta(s,color): s.ops=[o[:6]+(color,) for o in s.ops]; return s
def vacia(): return Caja(0,99,-99)
def de_signo(s,color=None):
    c=Caja(s.ancho); dx=-s.izq
    c.ops=[('t',t,dx,0,1,1,color) for t in s.trazos]+[('r',r,dx,0,1,1,color) for r in s.relleno]
    _,y0,_,y1=G.caja(s.trazos,s.relleno); c.arr=min(BORDE0,y0); c.aba=max(BORDE1,y1); return c
def sil(cv): return de_signo(G.silaba(cv))
def dig(d): return de_signo(G.digito(d))
def op(o): return de_signo(G.operador(o))
def pun(p): return de_signo(G.puntuacion(p))
def fila(cs,huecos):
    """boxes in a row; gaps = number or list (gap before each box from the second)"""
    c=vacia() if cs else Caja(); x=0
    for i,a in enumerate(cs):
        if i: x+=huecos if isinstance(huecos,(int,float)) else huecos[i-1]
        c.poner(a,x); x+=a.ancho
    c.ancho=x; return c
def cifras(n,g=None):
    g=M['hueco_silabas'] if g is None else g; cs=[];h=[]; n=str(n)
    for i,ch in enumerate(n):
        if i: h.append(CORTO if '.' in (ch,n[i-1]) else g)
        cs.append(de_signo(G.operador('decimal')) if ch=='.' else op('−') if ch in '-−' else dig(ch))
    return fila(cs,h)

# ---------- outside text (another script) inside a cartouche ----------
_lat={}
def latino(t,alto=4.0):
    """real outline of the Latin letter (Liberation Sans), capital height = given height"""
    from fontTools.ttLib import TTFont; from fontTools.pens.svgPathPen import SVGPathPen
    if 'f' not in _lat: f=TTFont(FUENTE_LATINA); _lat.update(f=f,s=f.getGlyphSet(),c=f.getBestCmap(),k=f['OS/2'].sCapHeight)
    k=alto/_lat['k']; c=Caja(); x=0
    for ch in t:
        n=_lat['c'].get(ord(ch),'.notdef'); p=SVGPathPen(_lat['s']); _lat['s'][n].draw(p)
        c.ops.append(('p',p.getCommands(),x,5.4,k,1,None)); x+=_lat['s'][n].width*k
    c.ancho=x; return c
def cartucho(t):
    a=latino(t); w=a.ancho+2.4; c=Caja(w)
    c.trazo(f'M 0.5 1.2 L 0.5 0 L {w-.5:.3f} 0 L {w-.5:.3f} 1.2'); c.trazo(f'M 0.5 5.55 L 0.5 6.75 L {w-.5:.3f} 6.75 L {w-.5:.3f} 5.55'); return c.poner(a,1.2)

# ---------- mathematics ----------
def _arco(h,izq,y0):
    d=min(1.2+.05*max(0,h-7),2.2); r=(h*h/4+d*d)/(2*d); a=math.degrees(math.asin(h/2/r)); ym=y0+h/2
    if izq: return f'M {d+.5:.3f} {y0:.3f} A {r+.5:.3f} {ym:.3f} {-2*a:.3f}',d+1
    return f'M .5 {y0:.3f} A {.5+d-r:.3f} {ym:.3f} {2*a:.3f}',d+1
def cerca(a,ab,ce):
    y0,y1=min(0,a.arr+.5),max(6.75,a.aba-.5); h=y1-y0; c=vacia()
    def lado(k,izq):
        if k in '()': t,w=_arco(h,izq,y0)
        elif k in '[]': w=2.2; t=(f'M 1.7 {y0} L .5 {y0} L .5 {y1} L 1.7 {y1}' if izq else f'M .5 {y0} L 1.7 {y0} L 1.7 {y1} L .5 {y1}')
        else:
            w=2.6; m=(y0+y1)/2; X=(2.1,1.4,.5) if izq else (.5,1.2,2.1)
            t=f'M {X[0]} {y0} L {X[1]} {y0+.7} L {X[1]} {m-.9} L {X[2]} {m} L {X[1]} {m+.9} L {X[1]} {y1-.7} L {X[0]} {y1}'
        return Caja(w,y0-.5,y1+.5).trazo(t)
    b=lado(ab,True); c.poner(b,0); c.poner(a,b.ancho+.9); d=lado(ce,False); c.poner(d,b.ancho+1.8+a.ancho); return c
REL=set('=≠≈≡<>≤≥∝∈∉⊂⊆→↔⇒⇔⇌'); BIN=set('+−×÷±∧∨∪∩')
def simbolo(cv): c=sil(cv); x=c.ancho+CORTO; t=pun("'"); return Caja(x+t.ancho).poner(c,0).poner(t,x)
def mate(a):
    k=a[0]
    if k=='num': return cifras(a[1])
    if k=='var': return simbolo(a[1])
    if k=='ext': return cartucho(a[1])
    if k=='op': return pun(a[1]) if a[1] in ',:!' else op(a[1])
    if k=='uni': return marco(str(a[1]),False)
    if k=='fila':
        cs=[];h=[];ant=None
        for x in a[1]:
            b=x if x[0]!='ind' else x[1]; o=b[1] if b[0]=='op' else None
            unario=o in ('−','±','+') and (ant is None or ant in BIN|REL|{',',':'})
            g=1.3
            if (o in REL|BIN and not unario) or ant in REL or (ant in BIN and not ant_un): g=2.3
            if ant in (',',':'): g=2.6
            if b[0]=='uni': g=1.6
            if cs: h.append(g)
            cs.append(mate(x)); ant=o if o else ''; ant_un=unario
        return fila(cs,h)
    if k=='ind':
        b=mate(a[1]); sb=mate(a[2]) if a[2] is not None else None; sp=mate(a[3]) if a[3] is not None else None
        if a[1][0]=='op' and a[1][1] in T.GRANDES_LIM:
            w=max(b.ancho,*(MENOR*x.ancho for x in (sb,sp) if x)); c=vacia(); c.poner(b,(w-b.ancho)/2)
            if sp: c.poner(sp,(w-MENOR*sp.ancho)/2,b.arr-.8-MENOR*sp.aba,MENOR)
            if sb: c.poner(sb,(w-MENOR*sb.ancho)/2,(b.aba if a[1][1]!='⇥' else 5.65)+.8-MENOR*sb.arr,MENOR)
            c.ancho=w; return c
        c=vacia(); c.poner(b,0); x=b.ancho+.7
        if sp: c.poner(sp,x,b.arr+3.1-MENOR*sp.aba,MENOR)
        if sb: c.poner(sb,x-(.9 if a[1]==('op','∫') else 0),b.aba-2.6-MENOR*sb.arr,MENOR)
        return c
    if k=='frac':
        n,d=mate(a[1]),mate(a[2]); e=.8; w=max(n.ancho,d.ancho)*e+1.6; c=Caja(w,2.9,3.9); c.trazo(f'M .5 {MATE} L {w-.5:.3f} {MATE}')
        c.poner(n,(w-n.ancho*e)/2,MATE-.5-.8-e*n.aba,e); c.poner(d,(w-d.ancho*e)/2,MATE+.5+.8-e*d.arr,e); c.ancho=w; return c
    if k=='raiz':
        r=mate(a[2]); i=mate(a[1]) if a[1] is not None else None; x0=max(0,(i.ancho*.5-1.2) if i else 0); y=r.arr-1.3; w=r.ancho; c=vacia()
        c.trazo(f'M {x0+.5:.3f} 4.3 L {x0+1.7:.3f} {r.aba-.5:.3f} L {x0+3.3:.3f} {y:.3f} L {x0+4.1+w:.3f} {y:.3f}'); c.poner(r,x0+4.1); c.arr=min(c.arr,y-.5); c.ancho=x0+4.6+w
        if i: c.poner(i,0,3.1-.5*i.aba,.5)
        return c
    if k in ('vec','bar'):
        b=mate(a[1]); w=sil('ta').ancho if a[1][0]=='var' else b.ancho; y=b.arr-1.5; c=vacia(); c.poner(b,0)
        c.trazo(f'M .5 {y} L {w-.5:.3f} {y}'+(f' M {w-1.5:.3f} {y-.9} L {w-.5:.3f} {y} L {w-1.5:.3f} {y+.9}' if k=='vec' else ''),g=.8); c.arr=y-(1.4 if k=='vec' else .5); return c
    if k=='par': return cerca(mate(a[3]),a[1],a[2])
    if k=='mat':
        R=[[mate(x) for x in r] for r in a[1]]; W=[max(r[j].ancho for r in R) for j in range(len(R[0]))]; c=vacia(); y=0
        for r in R:
            arr=min(x.arr for x in r); aba=max(x.aba for x in r); x=0
            for j,q in enumerate(r): c.poner(q,x+(W[j]-q.ancho)/2,y-arr); x+=W[j]+3
            y+=aba-arr+1.6
        c.ancho=sum(W)+3*(len(W)-1); h=y-1.6; d=Caja(c.ancho,MATE-h/2,MATE+h/2); d.ops=[]; q=Caja(0,99,-99); q.ops=c.ops; q.ancho=c.ancho; d.poner(q,0,MATE-h/2); d.arr,d.aba=MATE-h/2,MATE+h/2
        return cerca(d,'(',')')
    raise ValueError(a)

# ---------- chemistry and units ----------
def marco(n,arriba=True):
    """digits with a roof (element, atomic number) or a floor (SI base unit)"""
    a=cifras(n,1.5); e=.72; w=max(4,a.ancho*e); c=Caja(w); y=0 if arriba else 6.75; o=.55 if arriba else -.55
    c.trazo(f'M .5 {y+o} L .5 {y} L {w-.5:.3f} {y} L {w-.5:.3f} {y+o}'); return c.poner(a,(w-a.ancho*e)/2,(BORDE1-e*BORDE1) if arriba else (BORDE0-e*BORDE0),e)
def _abajo(c,a,g=.5): c.poner(a,c.ancho+g,BORDE1+.9-MENOR*BORDE1,MENOR)
def _arriba(c,a,g=.5): c.poner(a,c.ancho+g,BORDE0-1.0-MENOR*BORDE0,MENOR)
def parts(P):
    c=vacia(); x=0
    for p in P:
        if p[0]=='el':
            q=Caja()
            if p[3] is not None: _arriba(q,cifras(p[3]),0); q.poner(marco(str(p[1])),q.ancho+.5)
            else: q=marco(str(p[1]))
        else: q=cerca(parts(p[1]),'(',')')
        if p[2]>1: _abajo(q,cifras(p[2]))
        c.poner(q,x); x+=q.ancho+1.1
    c.ancho=x-1.1; return c
def quimica(a):
    cs=[]
    for x in a[1]:
        if x[0]=='mas': cs.append(op('+'))
        elif x[0]=='flecha':
            e=mate(T.leer_mat(x[2])) if x[2] else None; w=max(7,(e.ancho*MENOR+3) if e else 7); c=Caja(w,0.4,6.35)
            if x[1]=='⇌': c.trazo(f'M .5 2.4 L {w-.5:.3f} 2.4 L {w-2:.3f} .9'); c.trazo(f'M {w-.5:.3f} 4.35 L .5 4.35 L 2 5.85')
            else:
                c.trazo(f'M .5 {MATE} L {w-.5:.3f} {MATE}'); c.trazo(f'M {w-2:.3f} 1.875 L {w-.5:.3f} {MATE} L {w-2:.3f} 4.875')
                if x[1]=='↔': c.trazo(f'M 2 1.875 L .5 {MATE} L 2 4.875')
            if e: c.poner(e,(w-e.ancho*MENOR)/2,(0 if x[1]=='⇌' else 1.2)-MENOR*e.aba,MENOR)
            cs.append(c)
        else:
            _,n,P,q,e=x; c=parts(P)
            if q:
                s=op('−' if q[1]=='-' else '+'); _arriba(c,fila([cifras(q[0]),s],1.2) if q[0]>1 else s)
            if e: _abajo(c,de_signo(G.estado(e)),1)
            if n>1: d=cifras(n); c=vacia().poner(d,0).poner(c,d.ancho+1.5)
            cs.append(c)
    return fila(cs,2.6)

# ---------- running text ----------
def metrica(amplia=False): m=dict(M); m.update(M['amplia'] if amplia else {}); return m
def linea(S,m=M):
    """signs of one line -> box"""
    g=m['hueco_silabas']; extra=m['hueco_palabras']-g; c=Caja(); x=0; h=0; i=0; enf=None; ant=None; n=len(S)
    def pon(a,hueco):
        nonlocal x
        x+=hueco if x or c.ops else 0; c.poner(a,x); x+=a.ancho
    while i<n:
        s=S[i]
        if s=='esp': h+=extra if h else g+extra; i+=1; ant=s; continue
        if s=='enf':
            if enf is None: enf='ya'
            else: c.trazo(f'M {enf+.5:.3f} 8.75 L {x-.5:.3f} 8.75'); c.aba=max(c.aba,9.25); enf=None
            i+=1; continue
        hu=h or g; h=0
        if s=='e' or s=='nota':
            j=i+1
            while j<n and (S[j] in tuple('0123456789') or (S[j]=='−' and j==i+1)): j+=1
            a=cifras(''.join(S[i+1:j]))
            if s=='e': q=Caja(a.ancho*MENOR,99,-99); q.poner(a,0,3.6-MENOR*BORDE1,MENOR); q.trazo(f'M .5 4.9 L {q.ancho-.5:.3f} 4.9'); pon(q,CORTO)
            else: q=vacia(); q.poner(cerca(a,'(',')'),0,3.0-MENOR*BORDE1,MENOR); pon(q,CORTO)
            i=j; ant='fin'; continue
        if isinstance(s,tuple): a=cartucho(s[1]) if s[0]=='ext' else mate(T.leer_mat(s[1])) if s[0]=='mat' else quimica(T.leer_qui(s[1]))
        elif s in G._SIL: a=sil(s)
        elif s.isdigit():
            a=dig(s); j=i
            while j>0 and S[j-1] in tuple('0123456789'): j-=1
            f=i
            while f<n and S[f] in tuple('0123456789'): f+=1
            if (j==0 or S[j-1] not in ('decimal','e')) and f-j>=5 and i>j and (f-i)%3==0: hu=g+1.25      # thousands
            if ant=='decimal': hu=CORTO
        elif s=='decimal': a=op('decimal'); hu=CORTO
        elif s=="'": a=pun("'"); hu=CORTO
        elif s=='item': a=pun(','); h=m['hueco_palabras']
        elif s in ('−','%'): a=op(s)
        elif s=='-': a=pun(s); hu=1.25; h=1.25
        elif s=='nom': a=pun(s); h=1.25
        elif s in ('tit','sub'): i+=1; continue
        else: a=pun(s)
        pon(a,hu)
        if enf=='ya': enf=x-a.ancho
        ant=s; i+=1
    c.ancho=x; return c
def parrafos(t,ancho=None,amplia=False):
    """canonical text -> [(box, scale, space before)], breaking lines at words"""
    m=metrica(amplia); out=[]; aire=0
    for r in t.split('\n'):
        if not r: aire+=6; continue
        S=codec.signs(r); k={'tit':1.5,'sub':1.22}.get(S[0],1); L=[]; act=[]
        for s in S+['esp']:
            if s=='esp':
                pr=L+(['esp'] if L else [])+act
                if ancho and L and linea(pr,m).ancho*k>ancho: out.append((linea(L,m),k,aire)); aire=0; L=act
                else: L=pr
                act=[]
            else: act.append(s)
        out.append((linea(L,m),k,aire)); aire=3 if k>1 else 0
        if S[0]=='tit':
            c=out[-1][0]; c.trazo(f'M .5 9.4 L {c.ancho-.5:.3f} 9.4'); c.aba=10
    return out,m
def block(t,ancho=None,amplia=False):
    """text of several lines -> one box"""
    P,m=parrafos(t,ancho,amplia); c=vacia(); y=0
    for i,(l,k,aire) in enumerate(P):
        if i: y+=max(m['paso_linea'],pa+(-l.arr*k)+2.2)+aire
        c.poner(l,0,y,1) if k==1 else c.ops.extend((o[0],o[1],k*o[2],y+k*o[3],k*o[4],k*o[5],o[6]) for o in l.ops)
        c.ancho=max(c.ancho,l.ancho*k); c.arr=min(c.arr,y+l.arr*k); c.aba=max(c.aba,y+l.aba*k); pa=l.aba*k
    return c

# ---------- SVG ----------
def camino(t,dx,dy,k):
    o=[]; u=None; f=lambda v:('%.3f'%v).rstrip('0').rstrip('.')
    for s in G.segmentos(t):
        if s[0]=='L': p,q=s[1],s[2]
        else: p=G.punto(s[1],s[2],s[3])
        if u is None or math.hypot(u[0]-p[0],u[1]-p[1])>1e-6: o.append('M%s %s'%(f(dx+k*p[0]),f(dy+k*p[1])))
        if s[0]=='L': o.append('L%s %s'%(f(dx+k*q[0]),f(dy+k*q[1]))); u=q
        else:
            n=max(1,math.ceil(abs(s[4])/170))
            for j in range(1,n+1): u=G.punto(s[1],s[2],s[3]+s[4]*j/n); o.append('A%s %s 0 0 %d %s %s'%(f(s[2]*k),f(s[2]*k),s[4]>0,f(dx+k*u[0]),f(dy+k*u[1])))
    return ''.join(o)
def a_svg(c,x=0,y=0,k=1,color=TINTA):
    """SVG group with the box placed at (x,y), k pixels per unit"""
    o=[]
    for t,d,dx,dy,e,g,col in c.ops:
        cc=col or color; X,Y,K=x+k*dx,y+k*dy,k*e
        if t=='t': o.append('<path d="%s" fill="none" stroke="%s" stroke-width="%.3f"/>'%(camino(d,X,Y,K),cc,g*k))
        elif t=='r': o.append('<rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" fill="%s"/>'%(X+K*d[0],Y+K*d[1],K*d[2],K*d[3],cc))
        else: o.append('<path transform="translate(%.3f %.3f) scale(%.5f %.5f)" d="%s" fill="%s"/>'%(X,Y,K,-K,d,cc))
    return '<g stroke-linecap="round" stroke-linejoin="round">'+''.join(o)+'</g>'
def svg(c,k=8,margen=2,fondo='#fff',color=TINTA,titulo=None):
    w=(c.ancho+2*margen)*k; h=(c.aba-c.arr+2*margen)*k
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%.0f" height="%.0f" viewBox="0 0 %.2f %.2f" role="img">%s%s%s</svg>'%(w,h,w,h,
        '<title>%s</title>'%escape(titulo) if titulo else '','<rect width="100%%" height="100%%" fill="%s"/>'%fondo if fondo else '',a_svg(c,margen*k,(margen-c.arr)*k,k,color))
def to_png(ruta_svg,ruta_png,ancho=None):
    subprocess.run(['rsvg-convert',*(['-w',str(ancho)] if ancho else []),ruta_svg,'-o',ruta_png],check=True)
