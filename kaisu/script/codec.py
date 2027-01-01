"""Canonical text (Latin transcription) <-> signs <-> internal code. It draws nothing.

Signs: each syllable is one sign; 'esp' separates words; 'nom' opens a name (a capital in the transcription); '-' joins a compound.
Internal code 2.0: a syllable takes one to three bytes: [glide] consonant+vowel [final]."""
import re
from .. import phonology as F
from .glyphs import SYLLABLES, CONS, VOC
_SIL=set(SYLLABLES)
class ErrorTexto(ValueError): pass
PEGA_IZQ=set(',.?!:…)»%'); PEGA_DER=set('(«')
COD={c+v:8*i+j for i,c in enumerate(CONS) for j,v in enumerate(VOC)}                 # 0-111
DES={'j':112,'w':113}; FIN={'n':114,'l':115,'k':116}
BASE={',':130,'.':131,'?':132,'!':133,':':134,'…':135,'«':136,'»':137,'(':138,')':139,'decimal':140,'nl':141,'−':142,'e':143,'%':144,
      'enf':145,'tit':146,'sub':147,'item':148,'nota':149,'nom':150,'-':151}
OTROS={**{str(d):118+d for d in range(10)},'esp':128,"'":129,**BASE}
INV={v:k for k,v in COD.items()}; IDES={v:k for k,v in DES.items()}; IFIN={v:k for k,v in FIN.items()}; IOTR={v:k for k,v in OTROS.items()}
LARGOS={'ext':160,'mat':161,'qui':162}; INVL={v:k for k,v in LARGOS.items()}
PUA=0x10D000     # private use (plane 16), block of version 2: NOT an official Unicode encoding

_PAL=re.compile(r"([A-Za-z]+)('?)"); _NUM=re.compile(r'(−?)(\d+)(?:\.(\d+))?(?:e(−?)(\d+))?')

def _balance(t,i):
    n=0
    for j in range(i,len(t)):
        if t[j]=='{': n+=1
        elif t[j]=='}':
            n-=1
            if n==0: return j
    raise ErrorTexto('unclosed brace from position %d'%i)

def signs(t):
    """canonical text -> list of signs. Each sign is a key of COD or a tuple ('ext'|'mat'|'qui', content)."""
    out=[]; i=0; inicio=True
    while i<len(t):
        r=t[i:]
        if inicio:
            for m,k in (('## ','sub'),('# ','tit'),('- ','item')):
                if r.startswith(m): out.append(k); i+=len(m); break
            else: inicio=False
            if inicio: inicio=False; continue
            r=t[i:]
        c=t[i]
        if c==' ':
            if out and out[-1]=='esp': raise ErrorTexto('two spaces in a row at %d'%i)
            out.append('esp'); i+=1
        elif c=='\n': out.append('nl'); i+=1; inicio=True
        elif c=='‹':
            j=t.find('›',i)
            if j<0: raise ErrorTexto('unclosed ›')
            out.append(('ext',t[i+1:j])); i=j+1
        elif c=='$':
            j=t.find('$',i+1)
            if j<0: raise ErrorTexto('unclosed $')
            out.append(('mat',t[i+1:j])); i=j+1
        elif r.startswith('\\ce{'):
            j=_balance(t,i+3); out.append(('qui',t[i+4:j])); i=j+1
        elif r.startswith('[^'):
            m=re.match(r'\[\^(\d+)\]',r)
            if not m: raise ErrorTexto('badly written note at %d'%i)
            out.append('nota'); out+=list(m[1]); i+=m.end()
        elif c=='*': out.append('enf'); i+=1
        elif (m:=_PAL.match(t,i)):
            w=m[1]
            if w[0].isupper(): out.append('nom'); w=w[0].lower()+w[1:]; libre=True
            else: libre=False
            if w!=w.lower(): raise ErrorTexto('capital inside a word: %s'%m[1])
            try: P=F.syllabify(w)
            except ValueError as e: raise ErrorTexto(str(e))
            if not libre and not m[2] and F.errors(w): raise ErrorTexto('«%s»: %s'%(w,'; '.join(F.errors(w))))
            if any(x not in _SIL for x in P) or P[0][0]==F.INTERNAL: raise ErrorTexto('«%s» has a syllable that does not exist'%w)
            out+=P
            if m[2]: out.append("'")
            i=m.end()
        elif (m:=_NUM.match(t,i)):
            if m[1]: out.append('−')
            out+=list(m[2])
            if m[3]: out.append('decimal'); out+=list(m[3])
            if m[5]:
                out.append('e')
                if m[4]: out.append('−')
                out+=list(m[5])
            i=m.end()
        elif c in BASE and c!='e': out.append(c); i+=1
        else:
            m=re.match(r'\S+',r); raise ErrorTexto('cannot write %r (position %d)'%(m[0],i))
    return out

def text(S):
    """sequence of signs -> canonical text (exact inverse of signs)"""
    o=[]; i=0; n=len(S); may=False
    while i<n:
        s=S[i]
        if isinstance(s,tuple): o.append({'ext':'‹%s›','mat':'$%s$','qui':'\\ce{%s}'}[s[0]]%s[1])
        elif s in _SIL: o.append(s.capitalize() if may else s); may=False
        elif s=='nom': may=True
        elif s=='esp': o.append(' ')
        elif s=='nl': o.append('\n')
        elif s=='decimal': o.append('.')
        elif s=='enf': o.append('*')
        elif s=='tit': o.append('# ')
        elif s=='sub': o.append('## ')
        elif s=='item': o.append('- ')
        elif s=='nota':
            j=i+1
            while j<n and S[j] in tuple('0123456789'): j+=1
            o.append('[^'+''.join(S[i+1:j])+']'); i=j; continue
        else: o.append(s)
        i+=1
    return ''.join(o)

def encode(S):
    b=bytearray()
    for s in S:
        if isinstance(s,tuple):
            d=s[1].encode('utf8'); b.append(LARGOS[s[0]]); n=len(d)
            while True:
                b.append((n&127)|(128 if n>127 else 0)); n>>=7
                if not n: break
            b+=d
        elif s in _SIL:
            c,g,v,f=F.parts(s)
            if g: b.append(DES[g])
            b.append(COD[c+v])
            if f: b.append(FIN[f])
        else: b.append(OTROS[s])
    return bytes(b)
def decode(b):
    S=[]; i=0; g=''
    while i<len(b):
        c=b[i]; i+=1
        if c in INVL:
            n=k=0
            while True:
                x=b[i]; i+=1; n|=(x&127)<<k; k+=7
                if x<128: break
            S.append((INVL[c],b[i:i+n].decode('utf8'))); i+=n
        elif c in IDES: g=IDES[c]; continue
        elif c in INV:
            s=INV[c][0]+g+INV[c][1:]; g=''
            if i<len(b) and b[i] in IFIN: s+=IFIN[b[i]]; i+=1
            if s not in _SIL: raise ErrorTexto('syllable that does not exist: %s'%s)
            S.append(s)
        elif c in IOTR: S.append(IOTR[c])
        else: raise ErrorTexto('unassigned code: %d'%c)
    return S

def validate(t):
    """list of problems; empty if the canonical text is valid and reversible"""
    try: S=signs(t)
    except ErrorTexto as e: return [str(e)]
    p=[]
    from . import notation
    for s in S:
        if isinstance(s,tuple) and s[0]!='ext':
            try: (notation.leer_mat if s[0]=='mat' else notation.leer_qui)(s[1])
            except ValueError as e: p.append(str(e))
    if S.count('enf')%2: p.append('unclosed emphasis (*)')
    if text(S)!=t: p.append('not the canonical spelling; it would be: '+text(S))
    if text(decode(encode(S)))!=text(S): p.append('the internal code does not come back the same')
    return p
