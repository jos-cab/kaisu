"""Image reader (running text: syllables, digits and punctuation). It tests that the drawing can be read back
and that the orientation follows from the signs themselves. It assumes a clean image, without tilt or perspective."""
import io, subprocess, numpy as np
from PIL import Image
from . import glyphs as G, drawing as B
CLAVES=G.SYLLABLES+list('0123456789')+['-','nom',"'",',','.','?','!',':','…','«','»','(',')','decimal','−','%']
def rasterizar(svg,zoom=1):
    b=subprocess.run(['rsvg-convert','-b','white','-z',str(zoom)],input=svg.encode(),capture_output=True,check=True).stdout
    return 1-np.asarray(Image.open(io.BytesIO(b)).convert('L'))/255.
GIROS=[(e,r) for e in (0,1) for r in range(4)]                 # mirror, quarter turns
def transformar(a,e,r): return np.rot90(a[:,::-1] if e else a,r)
def deshacer(a,e,r): b=np.rot90(a,-r); return b[:,::-1] if e else b
def _tramos(v,junta):
    """runs with ink; joins those closer than 'junta'"""
    o=np.flatnonzero(v); 
    if not len(o): return []
    c=np.flatnonzero(np.diff(o)-1>=junta); return list(zip([o[0],*o[c+1]],[*(o[c]+1),o[-1]+1]))
def _grosor(a):
    b=a>.5; n=[]
    for m in (b,b.T):
        d=np.diff(np.pad(m.astype(np.int8),((0,0),(1,1))),axis=1); i=np.argwhere(d==1); f=np.argwhere(d==-1); n.append(f[:,1]-i[:,1])
    n=np.concatenate(n); return int(np.bincount(n).argmax())
_pl={}
def hoja(cajas,k,alto,y0=.5,zona=None,centrar=False):
    """draws several boxes at once (one call to rsvg) -> list of arrays"""
    W=[zona or max(1,round(b.ancho*k)) for b in cajas]; x=0; o=[]; X=[]
    for b,w in zip(cajas,W): X.append(x); o.append('<svg x="%d" y="0" width="%d" height="%d">%s</svg>'%(x,w,alto,B.a_svg(b,(w-b.ancho*k)/2 if centrar else 0,y0*k,k))); x+=w+4
    a=rasterizar('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d"><rect width="100%%" height="100%%" fill="#fff"/>%s</svg>'%(x,alto,''.join(o)))
    return [a[:,x0:x0+w] for x0,w in zip(X,W)]
def _plantillas(alto):
    """templates of the exact size"""
    if alto not in _pl:
        k=alto/7.75; C=[]
        for c in CLAVES:
            b=B.de_signo(G.silaba(c) if c in G._SIL else G.digito(c) if c.isdigit() else G.operador(c) if c in ('decimal','−','%') else G.puntuacion(c)); C.append(b)
        _pl[alto]=[(c,t.shape[1],t) for c,t in zip(CLAVES,hoja(C,k,alto))]
    return _pl[alto]
_gr={}
def _mejor(x,P,k):
    """closest template (normalised correlation), tested in groups of equal width"""
    h,w=x.shape; b=(-1,None); nx=np.sqrt((x*x).sum())
    for W in sorted({p[1] for p in P}):
        if abs(W-w)>max(2,.35*k): continue
        n=max(W,w); q=(h,W,n)
        if q not in _gr:
            C=[p for p in P if p[1]==W]; Y=np.stack([np.pad(t,((0,0),(0,n-W))).ravel() for _,_,t in C]); _gr[q]=([c for c,_,_ in C],Y/(np.linalg.norm(Y,axis=1)[:,None]+1e-9))
        C,Y=_gr[q]; s=Y@np.pad(x,((0,0),(0,n-w))).ravel()/nx; m=int(s.argmax())
        if s[m]>b[0]: b=(float(s[m]),C[m])
    return b
def _leer(a,g):
    """reads one orientation -> (score, signs)"""
    F=_tramos((a>.5).any(1),1.9*g); H=[y1-y0 for y0,y1 in F]
    if not F: return 0,[]
    alto=int(np.median(H)); k=alto/7.75
    if abs(k-g)>.35*g+1: return 0,[]
    P=_plantillas(alto); S=[]; pt=[]
    for n,(y0,y1) in enumerate(F):
        if n: S.append('nl')
        if abs((y1-y0)-alto)>1.2: y0=max(0,y1-alto)
        z=a[y0:y0+alto]; z=np.pad(z,((0,alto-z.shape[0]),(0,0))); ant=None
        for x0,x1 in _tramos((z>.5).any(0),1.1*k):
            s,c=_mejor(z[:,x0:x1],P,k); pt.append(s)
            if ant is not None and x0-ant>2.85*k: S.append('esp')
            S.append(c if c else '¿'); ant=x1
    return float(np.mean(pt)),S
def read(a):
    """image (ink=1) -> (orientation found, scores of the 8, signs). Orientation = (mirror, quarter turns) applied."""
    g=_grosor(a); R=[_leer(deshacer(a,e,r),g) for e,r in GIROS]; i=max(range(8),key=lambda j:R[j][0]); return GIROS[i],[round(r[0],3) for r in R],R[i][1]
