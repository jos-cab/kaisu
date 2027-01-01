"""Listens to a take with a phoneme recogniser and says which unit of a list it resembles most. Used only to choose between takes."""
import json
import numpy as np, onnxruntime as ort
from math import gcd
from scipy.signal import resample_poly
from scipy.special import logsumexp
# what the recogniser may write for each sound of Kaisu: the variants that the language allows, and the close sounds of other languages
HEARD = {'i': 'i iː ɪ iᵊ', 'e': 'e eː ɛ ɛː ə', 'a': 'a aː ɑ ɑː ʌ æ ɐ', 'o': 'o oː ɔ ɔː oʊ', 'u': 'u uː ʊ ɯ', 'ai': 'aɪ ai aj', 'au': 'aʊ au', 'oi': 'ɔɪ oi', 'p': 'p pʰ', 't': 't tʰ t̪ ʈ', 'k': 'k kʰ q c', 'b': 'b β v', 'd': 'd ð d̪ ɖ', 'g': 'ɡ ɣ ɟ', 'm': 'm', 'n': 'n ŋ n̪ ɲ', 'l': 'l ɫ ɾ r ɹ ʎ', 'j': 'j ʝ iː', 'w': 'w ʊ v', 'h': 'h x ɦ ç χ ħ', 'c': 'tʃ tɕ ts ʈʂ', 's': 's z ʂ'}
DIPH = ('ai', 'au', 'oi'); KEYS = list(HEARD); AT = {k: i for i, k in enumerate(KEYS)}
def sounds(w):
    o = []; i = 0
    while i < len(w): n = 2 if w[i:i + 2] in DIPH else 1; o.append(w[i:i + n]); i += n
    return o
class Recogniser:
    def __init__(s, model, vocab, threads=1):
        o = ort.SessionOptions(); o.intra_op_num_threads = threads; s.net = ort.InferenceSession(model, o); v = json.load(open(vocab, encoding='utf8')); s.blank = v['<pad>']; s.cols = {k: [v[x] for x in t.split() if x in v] for k, t in HEARD.items()}
    def listen(s, a, rate):
        """samples -> (log-probability of each sound of Kaisu, of silence), frame by frame"""
        g = gcd(rate, 16000); x = np.pad(resample_poly(a, 16000 // g, rate // g).astype(np.float32), (1200, 1200)); x = (x - x.mean()) / np.sqrt(x.var() + 1e-7)
        L = s.net.run(None, {s.net.get_inputs()[0].name: x[None].astype(np.float32)})[0][0]; L = L - logsumexp(L, -1, keepdims=True); P = np.stack([logsumexp(L[:, s.cols[k]], -1) for k in KEYS], 1)
        for d in DIPH: P[:, AT[d]] = np.logaddexp(P[:, AT[d]], -60)
        return P, L[:, s.blank]
def variants(w, pre, post):
    alts = [sounds(w)]                                # a diphthong may be heard as two vowels
    for d in DIPH: alts += [sum(([c] if c != d else list(d) for c in t), []) for t in list(alts) if d in t]
    return [[AT[c] for c in list(pre) + t + list(post)] for t in alts]
def table(units, pre='', post=''): q = [(u, v) for u in units for v in variants(u, pre, post)]; return [u for u, _ in q], [v for _, v in q]
def ctc(P, B, seqs):
    """log-likelihood of many sequences at once (forward algorithm)"""
    N = len(seqs); m = max(map(len, seqs)); y = np.zeros((N, m), int); ln = np.array([len(s) for s in seqs])
    for i, s in enumerate(seqs): y[i, :len(s)] = s
    S = 2 * m + 1; odd = np.arange(S) % 2 == 1; skip = np.zeros((N, S), bool); skip[:, 3::2] = y[:, 1:] != y[:, :-1]; A = np.full((N, S), -np.inf); A[:, 0] = B[0]; A[:, 1] = P[0, y[:, 0]]; yy = np.zeros((N, S), int); yy[:, 1::2] = y
    for t in range(1, len(B)):
        em = np.where(odd, P[t][yy], B[t]); X = np.logaddexp(A, np.concatenate([np.full((N, 1), -np.inf), A[:, :-1]], 1)); Z = np.concatenate([np.full((N, 2), -np.inf), A[:, :-2]], 1); A = np.logaddexp(X, np.where(skip, Z, -np.inf)) + em
    i = np.arange(N); return np.logaddexp(A[i, 2 * ln], A[i, 2 * ln - 1])
def ranked(P, B, tab):
    """units from the most to the least similar, with their scores"""
    best = {}
    for u, x in zip(tab[0], ctc(P, B, tab[1])): best[u] = max(best.get(u, -np.inf), x)
    return sorted(best, key=best.get, reverse=True), best
