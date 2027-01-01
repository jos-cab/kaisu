"""Technical notation: mathematics and chemistry. Reads a line of text, builds a tree and exports it to canonical text, LaTeX and MathML.
The drawing of the tree is in drawing.py."""
import re
from xml.sax.saxutils import escape
from .glyphs import SIMPLES as SYLLABLES, D
class ErrorTecnico(ValueError): pass
OPS={k:v['latex'] for k,v in D['signos'].items() if 'latex' in v}
GRANDES={'∑','∏','∫','⇥','∪','∩'}; GRANDES_LIM={'∑','∏','⇥'}
ALIAS={'-':'−','*':'×','<=':'≤','>=':'≥','!=':'≠','->':'→','<->':'↔','=>':'⇒','<=>':'⇔','~':'≈'}
NOMBRES={'sum':'∑','prod':'∏','int':'∫','lim':'⇥','d':'d','partial':'∂','nabla':'∇','Delta':'Δ','in':'∈','notin':'∉','subset':'⊂','subseteq':'⊆','cup':'∪','cap':'∩',
 'emptyset':'∅','neg':'¬','land':'∧','lor':'∨','forall':'∀','exists':'∃','to':'→','Rightarrow':'⇒','Leftrightarrow':'⇔','infty':'∞','times':'×','div':'÷','pm':'±','neq':'≠','leq':'≤',
 'geq':'≥','approx':'≈','equiv':'≡','propto':'∝','leftrightarrow':'↔'}
ABRE={'(':')','[':']','{|':'|}'}

# ---------- mathematics ----------
def _fichas(t):
    out=[]; i=0
    while i<len(t):
        c=t[i]; r=t[i:]
        if c==' ': i+=1; continue
        if c=='"':
            j=t.find('"',i+1)
            if j<0: raise ErrorTecnico('unclosed quotes'); 
            out.append(('ext',t[i+1:j])); i=j+1; continue
        m=re.match(r'\\([A-Za-z]+)',r)
        if m:
            n=m[1]; i+=m.end()
            if n in NOMBRES: out.append(('op',NOMBRES[n]))
            elif n in ('frac','sqrt','vec','bar','matrix','unit'): out.append(('mac',n))
            else: raise ErrorTecnico('unknown command: \\'+n)
            continue
        if r.startswith('\\\\'): out.append(('fila',)); i+=2; continue
        if r.startswith('\\{') or r.startswith('\\}'): out.append(('del','{' if r[1]=='{' else '}')); i+=2; continue
        m=re.match(r'\d+(\.\d+)?',r)
        if m: out.append(('num',m[0])); i+=m.end(); continue
        if r[:2] in SYLLABLES: out.append(('var',r[:2])); i+=2; continue
        a=next((a for a in ('<=>','<->','<=','>=','!=','->','=>') if r.startswith(a)),None)
        if a: out.append(('op',ALIAS[a])); i+=len(a); continue
        if c in ALIAS: out.append(('op',ALIAS[c])); i+=1; continue
        if c in '{}^_&()[],:!%': out.append((c,)); i+=1; continue
        if c in OPS: out.append(('op',c)); i+=1; continue
        raise ErrorTecnico('cannot read %r in %r'%(c,t))
    return out
class _Lector:
    def __init__(s,F): s.F=F; s.i=0
    def ve(s): return s.F[s.i] if s.i<len(s.F) else None
    def sigue(s): x=s.ve(); s.i+=1; return x
    def pide(s,x):
        y=s.sigue()
        if y!=x: raise ErrorTecnico('expected %r and found %r'%(x,y))
    def grupo(s):
        if s.ve()==('{',): s.sigue(); e=s.serie([('}',)]); s.pide(('}',)); return e
        return s.atomo()
    def serie(s,fin):
        H=[]
        while s.ve() is not None and s.ve() not in fin:
            a=s.atomo(); sub=sup=None
            while s.ve() in (('^',),('_',)):
                q=s.sigue()[0]; g=s.grupo()
                if q=='^':
                    if sup is not None: raise ErrorTecnico('two exponents')
                    sup=g
                else:
                    if sub is not None: raise ErrorTecnico('two subscripts')
                    sub=g
            H.append(('ind',a,sub,sup) if (sub is not None or sup is not None) else a)
        return H[0] if len(H)==1 else ('fila',tuple(H))
    def atomo(s):
        f=s.sigue()
        if f is None: raise ErrorTecnico('something is missing at the end')
        k=f[0]
        if k in ('num','var','ext','op'): return f
        if k=='{': e=s.serie([('}',)]); s.pide(('}',)); return e
        if k in '([':
            c=ABRE[k]; e=s.serie([(c,)]); s.pide((c,)); return ('par',k,c,e)
        if f==('del','{'): e=s.serie([('del','}')]); s.pide(('del','}')); return ('par','{','}',e)
        if k in ',:!%': return ('op',k)
        if k=='mac':
            n=f[1]
            if n=='frac': a=s.grupo(); return ('frac',a,s.grupo())
            if n=='sqrt':
                r=None
                if s.ve()==('[',): s.sigue(); r=s.serie([(']',)]); s.pide((']',))
                return ('raiz',r,s.grupo())
            if n in ('vec','bar'): return (n,s.grupo())
            if n=='unit':
                s.pide(('{',)); t=s.sigue(); s.pide(('}',))
                if t[0]!='num' or t[1] not in '1234567' or len(t[1])!=1: raise ErrorTecnico('unit: a number from 1 to 7')
                return ('uni',int(t[1]))
            if n=='matrix':
                s.pide(('{',)); R=[[]]
                while True:
                    R[-1].append(s.serie([('&',),('fila',),('}',)])); x=s.sigue()
                    if x==('}',): break
                    if x is None: raise ErrorTecnico('unclosed matrix')
                    if x==('fila',): R.append([])
                if len({len(r) for r in R})!=1: raise ErrorTecnico('rows of different length')
                return ('mat',tuple(map(tuple,R)))
        raise ErrorTecnico('out of place: %r'%(f,))
def leer_mat(t):
    L=_Lector(_fichas(t)); e=L.serie([])
    if L.i<len(L.F): raise ErrorTecnico('unexpected %r'%(L.F[L.i],))
    return e
RNOM={v:k for k,v in reversed(list(NOMBRES.items()))}
def _g(a): return '{'+can_mat(a)+'}'
def can_mat(a):
    """tree -> canonical text (one form per tree)"""
    k=a[0]
    if k in ('num','var'): return a[1]
    if k=='ext': return '"%s"'%a[1]
    if k=='op': return '\\d ' if a[1]=='d' else a[1]
    if k=='fila': return ' '.join(('{'+can_mat(x)+'}') if x[0]=='fila' else can_mat(x).strip() for x in a[1]) if a[1] else ''
    if k=='ind':
        b=a[1]; o=_g(b) if b[0] in ('fila','ind') else can_mat(b).strip()
        return o+('_'+_g(a[2]) if a[2] is not None else '')+('^'+_g(a[3]) if a[3] is not None else '')
    if k=='frac': return '\\frac'+_g(a[1])+_g(a[2])
    if k=='raiz': return '\\sqrt'+('['+can_mat(a[1])+']' if a[1] is not None else '')+_g(a[2])
    if k in ('vec','bar'): return '\\'+k+_g(a[1])
    if k=='uni': return '\\unit{%d}'%a[1]
    if k=='par': o,c=(('\\{','\\}') if a[1]=='{' else (a[1],a[2])); return o+can_mat(a[3])+c
    if k=='mat': return '\\matrix{'+' \\\\ '.join(' & '.join(can_mat(c) for c in r) for r in a[1])+'}'
SI=['s','m','kg','A','K','mol','cd']     # order of the SI brochure
def latex(a):
    k=a[0]; G=lambda x:'{'+latex(x)+'}'
    if k=='num': return a[1]
    if k=='var': return '\\mathrm{%s}'%a[1]
    if k=='ext': return '\\operatorname{%s}'%a[1]
    if k=='op': return {',':', ',':':':','!':'!','%':'\\%'}.get(a[1]) or OPS[a[1]]+' '
    if k=='fila': return ''.join(latex(x) for x in a[1])
    if k=='ind': return (G(a[1]) if a[1][0] in ('fila','ind') else latex(a[1]).strip())+('_'+G(a[2]) if a[2] is not None else '')+('^'+G(a[3]) if a[3] is not None else '')
    if k=='frac': return '\\frac'+G(a[1])+G(a[2])
    if k=='raiz': return '\\sqrt'+('['+latex(a[1])+']' if a[1] is not None else '')+G(a[2])
    if k=='vec': return '\\vec'+G(a[1])
    if k=='bar': return '\\overline'+G(a[1])
    if k=='uni': return '\\,\\mathrm{%s}'%SI[a[1]-1]
    if k=='par': o,c=(('\\{','\\}') if a[1]=='{' else (a[1],a[2])); return '\\left%s%s\\right%s'%(o,latex(a[3]),c)
    if k=='mat': return '\\begin{pmatrix}'+'\\\\'.join('&'.join(latex(c) for c in r) for r in a[1])+'\\end{pmatrix}'
def _mm(a):
    k=a[0]
    if k=='num': return '<mn>%s</mn>'%a[1]
    if k=='var': return '<mi mathvariant="normal">%s</mi>'%a[1]
    if k=='ext': return '<mi>%s</mi>'%escape(a[1])
    if k=='op': return '<mo>%s</mo>'%escape({'⇥':'lim','d':'d'}.get(a[1],a[1]))
    if k=='fila': return '<mrow>'+''.join(map(_mm,a[1]))+'</mrow>'
    if k=='ind':
        b,sb,sp=a[1:]; lim=b[0]=='op' and b[1] in GRANDES_LIM
        if sb is not None and sp is not None: t='munderover' if lim else 'msubsup'; return '<%s>%s%s%s</%s>'%(t,_mm(b),_mm(sb),_mm(sp),t)
        t=('munder' if lim else 'msub') if sb is not None else ('mover' if lim else 'msup'); return '<%s>%s%s</%s>'%(t,_mm(b),_mm(sb if sb is not None else sp),t)
    if k=='frac': return '<mfrac>%s%s</mfrac>'%(_mm(a[1]),_mm(a[2]))
    if k=='raiz': return '<msqrt>%s</msqrt>'%_mm(a[2]) if a[1] is None else '<mroot>%s%s</mroot>'%(_mm(a[2]),_mm(a[1]))
    if k in ('vec','bar'): return '<mover accent="true">%s<mo>%s</mo></mover>'%(_mm(a[1]),'→' if k=='vec' else '¯')
    if k=='uni': return '<mi mathvariant="normal">%s</mi>'%SI[a[1]-1]
    if k=='par': return '<mrow><mo fence="true">%s</mo>%s<mo fence="true">%s</mo></mrow>'%(a[1],_mm(a[3]),a[2])
    if k=='mat': return '<mrow><mo>(</mo><mtable>'+''.join('<mtr>'+''.join('<mtd>%s</mtd>'%_mm(c) for c in r)+'</mtr>' for r in a[1])+'</mtable><mo>)</mo></mrow>'
def mathml(a): return '<math xmlns="http://www.w3.org/1998/Math/MathML">'+_mm(a)+'</math>'

# ---------- chemistry ----------
SIMBOLOS='''H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og'''.split()
NUMERO={s:i+1 for i,s in enumerate(SIMBOLOS)}; NUMERO.update({'n':0,'e':-1}); SIMB={v:k for k,v in NUMERO.items()}
FLECHAS={'<=>':'⇌','<->':'↔','->':'→'}
def leer_qui(t):
    """'2H2 + O2 -> 2H2O(l)' -> ('reac', items). Elements are kept as atomic numbers."""
    i=0; out=[]; esp=lambda j:next((k for k in range(j,len(t)) if t[k]!=' '),len(t))
    i=esp(0)
    if i>=len(t): raise ErrorTecnico('empty formula')
    while i<len(t):
        f=next((f for f in FLECHAS if t.startswith(f,i)),None)
        if f:
            i+=len(f); c=None
            if t[i:i+1]=='[': j=t.index(']',i); c=can_mat(leer_mat(t[i+1:j])); i=j+1
            out.append(('flecha',FLECHAS[f],c)); i=esp(i); continue
        if t[i]=='+' and out and out[-1][0]=='term': out.append(('mas',)); i=esp(i+1); continue
        if out and out[-1][0]=='term': raise ErrorTecnico('missing + or arrow in %r'%t[i:])
        m=re.compile(r'(\d+)\s*(?=[A-Z(\[^en])').match(t,i); coef=int(m[1]) if m else 1
        if m: i=m.end()
        P,i=_partes(t,i,0); carga=None; est=None
        m=re.compile(r'\^\{?(\d*)([+-])\}?').match(t,i)
        if m: carga=(int(m[1] or 1),m[2]); i=m.end()
        m=re.compile(r'\s*\((s|l|g|aq)\)').match(t,i)
        if m: est=m[1]; i=m.end()
        if not P: raise ErrorTecnico('cannot read %r'%t[i:])
        out.append(('term',coef,P,carga,est)); i=esp(i)
    if out[-1][0]=='mas': raise ErrorTecnico('missing term at the end')
    return ('reac',tuple(out))
def _partes(t,i,n):
    P=[]
    while i<len(t):
        m=re.compile(r'\((s|l|g|aq)\)').match(t,i)
        if m: break
        if t[i]=='(':
            Q,i=_partes(t,i+1,n+1)
            if t[i:i+1]!=')': raise ErrorTecnico('unclosed parenthesis')
            m=re.compile(r'\d*').match(t,i+1); P.append(('grupo',Q,int(m[0] or 1))); i=m.end(); continue
        m=re.compile(r'(?:\^\{(\d+)\}(?:_\{(-?\d+)\})?)?([A-Z][a-z]?|[en])(\d*)').match(t,i)
        if not m: break
        s=m[3]; c=m[4]; fin=m.end()
        if s not in NUMERO:
            if s[0] in NUMERO and len(s)==2 and s[1] not in 'en': raise ErrorTecnico('unknown element: '+s)
            if s[0] in NUMERO: s=s[0]; c=''; fin=m.start(3)+1
            else: raise ErrorTecnico('unknown element: '+s)
        Z=NUMERO[s]
        if m[2] and int(m[2])!=Z: raise ErrorTecnico('the atomic number of %s is %d, not %s'%(s,Z,m[2]))
        P.append(('el',Z,int(c or 1),int(m[1]) if m[1] else None)); i=fin
    return tuple(P),i
def _cp(P): return ''.join('('+_cp(p[1])+')'+(str(p[2]) if p[2]>1 else '') if p[0]=='grupo' else ('^{%d}_{%d}'%(p[3],p[1]) if p[3] is not None else '')+SIMB[p[1]]+(str(p[2]) if p[2]>1 else '') for p in P)
def can_qui(a):
    o=[]
    for x in a[1]:
        if x[0]=='mas': o.append('+')
        elif x[0]=='flecha': o.append({v:k for k,v in FLECHAS.items()}[x[1]]+('[%s]'%x[2] if x[2] else ''))
        else:
            _,c,P,q,e=x; o.append((str(c) if c>1 else '')+_cp(P)+('^{%s%s}'%(q[0] if q[0]>1 else '',q[1]) if q else '')+('(%s)'%e if e else ''))
    return ' '.join(o)
def latex_qui(a):
    o=[]
    for x in a[1]:
        if x[0]=='mas': o.append('+')
        elif x[0]=='flecha': o.append({'→':'->','⇌':'<=>','↔':'<->'}[x[1]]+('[$%s$]'%latex(leer_mat(x[2])) if x[2] else ''))
        else: o.append(can_qui(('reac',(x,))))
    return '\\ce{'+' '.join(o)+'}'
def _mq(P):
    o=''
    for p in P:
        if p[0]=='grupo': b='<mrow><mo>(</mo>%s<mo>)</mo></mrow>'%_mq(p[1]); o+=b if p[2]==1 else '<msub>%s<mn>%d</mn></msub>'%(b,p[2])
        else:
            b='<mi mathvariant="normal">%s</mi>'%SIMB[p[1]]; n='<mn>%d</mn>'%p[2] if p[2]>1 else '<none/>'
            o+='<mmultiscripts>%s%s<none/><mprescripts/><mn>%d</mn><mn>%d</mn></mmultiscripts>'%(b,n,p[1],p[3]) if p[3] is not None else (b if p[2]==1 else '<msub>%s%s</msub>'%(b,n))
    return o
def mathml_qui(a):
    o=''
    for x in a[1]:
        if x[0]=='mas': o+='<mo>+</mo>'
        elif x[0]=='flecha': o+='<mo>%s</mo>'%x[1] if not x[2] else '<mover><mo>%s</mo>%s</mover>'%(x[1],_mm(leer_mat(x[2])))
        else:
            _,c,P,q,e=x; b='<mrow>'+_mq(P)+'</mrow>'
            if q: b='<msup>%s<mrow>%s<mo>%s</mo></mrow></msup>'%(b,'<mn>%d</mn>'%q[0] if q[0]>1 else '','−' if q[1]=='-' else '+')
            o+=('<mn>%d</mn>'%c if c>1 else '')+b+('<mtext>(%s)</mtext>'%e if e else '')
    return '<math xmlns="http://www.w3.org/1998/Math/MathML"><mrow>'+o+'</mrow></math>'
def atomos(P):
    n={}
    for p in P:
        if p[0]=='grupo':
            for z,k in atomos(p[1]).items(): n[z]=n.get(z,0)+k*p[2]
        else: n[p[1]]=n.get(p[1],0)+p[2]
    return n
def balance(a):
    """difference of atoms and charge between the two sides; {} if it is balanced"""
    lado=1; n={}
    for x in a[1]:
        if x[0]=='flecha': lado=-1
        elif x[0]=='term':
            for z,k in atomos(x[2]).items():
                if z>0: n[SIMB[z]]=n.get(SIMB[z],0)+lado*x[1]*k
            if x[3]: n['carga']=n.get('carga',0)+lado*x[1]*x[3][0]*(1 if x[3][1]=='+' else -1)
    return {k:v for k,v in n.items() if v}
