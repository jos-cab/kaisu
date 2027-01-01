"""Builds the font (TTF + WOFF2) from script-assets/spec/glyphs.json.
The stored text is still the transcription in ordinary letters: the font joins consonant+vowel with OpenType
substitutions (ccmp), so copying, searching and screen readers work with the transcription."""
import math, os, subprocess, shutil
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from . import glyphs as G, drawing as B, codec
U=90                                        # font units per stroke unit (em = 1000)
def _arco(c,r,a0,g):
    n=max(1,math.ceil(abs(g)/45)); o=[]
    for i in range(n):
        m=math.radians(a0+g*(i+.5)/n); k=r/math.cos(math.radians(g/n/2)); f=G.punto(c,r,a0+g*(i+1)/n); o.append(((c[0]+k*math.cos(m),c[1]+k*math.sin(m)),f))
    return o
def contornos(s,w):
    """a segment with thickness w and round ends -> contours [(start, [('l',p)|('q',control,p)])]"""
    h=w/2
    if s[0]=='L':
        (x0,y0),(x1,y1)=s[1],s[2]; a=math.degrees(math.atan2(y1-y0,x1-x0)) if s[1]!=s[2] else 0
        return [(G.punto(s[1],h,a-90),[('l',G.punto(s[2],h,a-90))]+[('q',*q) for q in _arco(s[2],h,a-90,180)]+[('l',G.punto(s[1],h,a+90))]+[('q',*q) for q in _arco(s[1],h,a+90,180)])]
    _,c,r,a0,g=s
    if abs(g)>=359.9: return [(G.punto(c,r+h,0),[('q',*q) for q in _arco(c,r+h,0,360)]),(G.punto(c,r-h,0),[('q',*q) for q in _arco(c,r-h,0,-360)])]
    if g<0: a0,g=a0+g,-g
    f=a0+g; p0,p1=G.punto(c,r,a0),G.punto(c,r,f)
    return [(G.punto(c,r+h,a0),[('q',*q) for q in _arco(c,r+h,a0,g)]+[('q',*q) for q in _arco(p1,h,f,180)]+[('q',*q) for q in _arco(c,r-h,f,-g)]+[('q',*q) for q in _arco(p0,h,a0+180,180)])]
def glifo(caja,lsb):
    p=TTGlyphPen(None); T=lambda q:(round((q[0]+lsb)*U),round((B.BORDE1-q[1])*U))
    for t,d,dx,dy,k,g,_ in caja.ops:
        if t=='r':
            x,y,w,h=dx+k*d[0],dy+k*d[1],k*d[2],k*d[3]; Q=[(x,y),(x+w,y),(x+w,y+h),(x,y+h)]; p.moveTo(T(Q[0])); [p.lineTo(T(q)) for q in Q[1:]]; p.closePath(); continue
        for s in G.segmentos(d):
            for ini,R in contornos(s,g/k):
                z=lambda q:T((dx+k*q[0],dy+k*q[1])); p.moveTo(z(ini))
                for r in R: p.lineTo(z(r[1])) if r[0]=='l' else p.qCurveTo(z(r[1]),z(r[2]))
                p.closePath()
    g=p.glyph(); 
    if g.numberOfContours>0: g.flags[0]|=0x40     # OVERLAP_SIMPLE
    return g
DIG=['zero','one','two','three','four','five','six','seven','eight','nine']
def build(ruta,amplia=False):
    m=B.metrica(amplia); gap=m['hueco_silabas']; C={}; adv={}; cm={}; L=gap/2
    def poner(n,caja,lsb=L,rsb=L,u=()): C[n]=glifo(caja,lsb); adv[n]=(round((caja.ancho+lsb+rsb)*U),round(lsb*U)); [cm.__setitem__(x,n) for x in u]
    C['.notdef']=glifo(B.Caja(4).trazo('M .5 0 L 3.5 0 L 3.5 6.75 L .5 6.75 L .5 0'),L); adv['.notdef']=(round((4+gap)*U),round(L*U))
    vac=TTGlyphPen(None).glyph()
    for n,a,u in (('space',m['hueco_palabras']-gap,(32,0xA0)),('fino',1.25,(0x202F,0x2009))): C[n]=TTGlyphPen(None).glyph(); adv[n]=(round(a*U),0); [cm.__setitem__(x,n) for x in u]
    # loose components = a visible error: the missing area is shown with dots
    for k in G.CONS+list('ieaou'):
        c=B.de_signo(G.componente(k)); y=5.3 if k in G.CONS else 1.1
        for x in (0,1.6,3.2): c.ops.append(('r',(x,y,.8,.8),0,0,1,1,None))
        poner('suelta.'+k,c,u=(ord(k),))
        if k in G.CONS: poner('may.'+k,c,u=(ord(k.upper()),))
        if k in 'nlk': poner('final.'+k,c)
    for x in G.SYLLABLES: poner(x,B.sil(x))
    for x,c in codec.COD.items():
        if x in G._SIL: cm[codec.PUA+c]=x
    for i,n in enumerate(DIG):
        poner(n,B.dig(str(i)),u=(48+i,codec.PUA+118+i)); c=B.vacia(); c.poner(B.dig(str(i)),0,3.1-B.MENOR*B.BORDE1,B.MENOR); poner(n+'.sup',c,.35,.35,({1:0xB9,2:0xB2,3:0xB3}.get(i,0x2070+i),))
        c=B.vacia(); B._abajo(c,B.dig(str(i)),0); poner(n+'.sub',c,.35,.35,(0x2080+i,))
    for s,u in (('+',0x207A),('−',0x207B)): c=B.vacia(); c.poner(B.op(s),0,3.1-B.MENOR*B.BORDE1,B.MENOR); poner('sup%04X'%u,c,.35,.35,(u,))
    poner('decimal',B.op('decimal'),B.CORTO-L,B.CORTO-L); poner('corte',B.pun("'"),B.CORTO-L,L,(39,0x2019))
    for p in G.D['puntuacion']:
        if p=='nom': poner('nombre',B.pun(p),L,1.25-L)
        elif p=='-': poner('guion',B.pun(p),1.25-L,1.25-L,u=(0x2D,0x2010))
        elif p!="'": poner('p%04X'%ord(p),B.pun(p),u=(ord(p),))
    for o,d in G.D['signos'].items():
        if o in ('decimal','d'): continue
        u=int(d['u'],16); poner('s%04X'%u,B.op(o),u=(u,)+((0x2A,) if o=='×' else ()))
    poner('numbersign',B.op('≡'),u=(35,)); poner('at',B.op('≡'),u=(64,))
    for z in range(1,119): poner('el%d'%z,B.marco(str(z)),.55,.55)
    for z in range(1,8): poner('uni%d'%z,B.marco(str(z),False))
    orden=['.notdef']+[n for n in C if n!='.notdef']
    fb=FontBuilder(1000,isTTF=True); fb.setupGlyphOrder(orden); fb.setupCharacterMap(cm); fb.setupGlyf(C); fb.setupHorizontalMetrics({n:(adv[n][0],C[n].xMin if getattr(C[n],'numberOfContours',0)>0 else 0) for n in orden})
    up=round((m['paso_linea']-B.BORDE1-1.2-B.BORDE0+B.BORDE0)*U); up=850; dn=round(m['paso_linea']*U)-up
    nom='Columna '+('Amplia' if amplia else 'Regular'); ps=nom.replace(' ','-')
    fb.setupHorizontalHeader(ascent=up,descent=-dn); fb.setupOS2(sTypoAscender=up,sTypoDescender=-dn,sTypoLineGap=0,usWinAscent=1000,usWinDescent=300,sxHeight=698,sCapHeight=698,achVendID='PRIV')
    fb.setupNameTable(dict(familyName='Columna'+(' Amplia' if amplia else ''),styleName='Regular',uniqueFontIdentifier=ps+' 2.0',fullName=nom,psName=ps,version='Version 2.000',description='Fuente de prueba. El texto se guarda en transcripcion latina; los codigos de uso privado no son una codificacion oficial de Unicode.'))
    fb.setupPost(isFixedPitch=0)
    nl=lambda x,fin: [('final.' if fin and i==len(x)-1 else 'suelta.')+ch for i,ch in enumerate(x)]
    F=['languagesystem DFLT dflt;','languagesystem latn dflt;','@D=[%s];'%' '.join(DIG),'@V=[%s];'%' '.join('suelta.'+v for v in 'ieaou'),'@F=[suelta.n suelta.l suelta.k];','@FF=[final.n final.l final.k];','feature ccmp {']
    F+=['  lookup MAYUSCULA {']+['    sub may.%s by nombre suelta.%s;'%(k,k) for k in G.CONS]+['  } MAYUSCULA;']      # name
    F+=['  lookup FINAL {',"    ignore sub @V @F' @V;","    sub @V @F' by @FF;",'  } FINAL;']                         # n, l, k close the syllable if no vowel follows
    F+=['  lookup SILABA {']+['    sub %s by %s;'%(' '.join(nl(x,x[-1] in 'nlk')),x) for x in sorted(G.SYLLABLES,key=lambda x:(-len(x),x))]+['  } SILABA;','  lookup TECNICA {']
    F+=['  sub numbersign %s by el%d;'%(' '.join(DIG[int(x)] for x in str(z)),z) for z in range(118,0,-1)]+['  sub at %s by uni%d;'%(DIG[z],z) for z in range(1,8)]
    F+=['  } TECNICA;','} ccmp;','feature calt {',"  sub @D p002E' @D by decimal;",'} calt;']
    addOpenTypeFeaturesFromString(fb.font,'\n'.join(F)); fb.font['head'].created=fb.font['head'].modified=3881692800     # fixed date: reproducible file
    fb.font.recalcTimestamp=False; fb.save(ruta); 
    if shutil.which('woff2_compress'): subprocess.run(['woff2_compress',ruta],check=True,capture_output=True)      # the web version of the font
    return len(orden)
