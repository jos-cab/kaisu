"""Makes the takes of the recorded voice: every syllable, every word of two syllables and every name of the documents, said inside a carrier phrase by a Spanish voice that receives sounds, never letters.
Each unit is tried in several ways and the take that a phoneme recogniser identifies best is kept.

   python3 tools/voice/make.py OUT --voice voice.onnx --config voice.onnx.json --recogniser model.onnx --vocab vocab.json [--part 0/3] [--only man,nolsel]
   python3 tools/voice/pack.py OUT

Models, licences and limits: docs/en/voice.md. Needs numpy, scipy, onnx, onnxruntime. Several parts can run at the same time; an interrupted run continues where it stopped."""
import argparse, csv, glob, json, os, re, sys, wave
import numpy as np, onnxruntime as ort
RA = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); sys.path.insert(0, RA)
from kaisu import phonology as F, text, lexicon as L
from recogniser import Recogniser, ranked, table
DI = [{'ai': ['aɪ'], 'au': ['a', 'u'], 'oi': ['o', 'i']}, {'ai': ['a', 'i'], 'au': ['aʊ'], 'oi': ['o', 'ɪ']}, {'ai': ['a', 'j'], 'au': ['a', 'w'], 'oi': ['o', 'j']}]      # ways to ask for a diphthong
SAY = {'c': ['t', 'ʃ'], 'h': ['x'], 'g': ['ɡ']}
q = lambda s: s.split('_')
# carriers: what is said before and after, and the sounds of both that the recogniser should expect. c: the unit ends the phrase or stands alone; m: it is inside
CARRIERS = {'c': [(q('d_ˈ_i_ɣ_o_,_ '), ['.'], 'go', ''), (q('l_a_ _p_a_l_ˈ_a_β_ɾ_a_ _ˈ_e_s_ '), ['.'], 'es', ''), (q('d_ˈ_i_ɣ_o_ '), ['.'], 'go', ''), (q('u_n_ _b_w_ˈ_e_n_o_,_ '), ['.'], 'no', '')],
            'm': [(q('d_ˈ_i_ɣ_o_ '), q(' _t_ɾ_ˈ_e_s_.'), 'go', 'tle'), (q('n_ˈ_o_ '), q(' _t_ɾ_ˈ_e_s_.'), 'no', 'tle'), (q('l_a_ '), q(' _t_ɾ_ˈ_e_s_.'), 'la', 'tle')]}
def names():
    """names used in the examples and documents, in their spoken form"""
    G = [r['example_gloss'] for r in L.roots().values()] + [r['gloss'] for f in ('phrases', 'dialogues') for r in csv.DictReader(open(f'{RA}/examples/{f}.tsv', encoding='utf8'), delimiter='\t', quoting=csv.QUOTE_NONE)]
    for f in glob.glob(f'{RA}/docs/source/*/*.md'): G += re.findall(r'\{\{[A-Z]: (.*?)\s*\}\}', open(f, encoding='utf8').read())
    return {text.name_form(p[1:]).lower() for g in G for t in g.split() for p in t.split('-') if p[:1] == '='}
SYL = sorted(F.SYLLABLES); INNER = ['s' + r for r in sorted(F.RIMES)]; WORDS = sorted(set(L.by_form()) | set(F.GRID)); EXTRA = names() - set(SYL); UNITS = SYL + INNER + sorted({w for w in WORDS if F.count_syllables(w) > 1} | EXTRA)
def near(w):
    """the unit and those that could be taken for it"""
    o = {w}; M = {}
    for g in ('ptk', 'bdg', 'mn', 'ie', 'ou', 'pb', 'td', 'kg', 'lw', 'jw', 'hk', 'ct', 'ea', 'ao'):
        for a in g: M.setdefault(a, set()).update(set(g) - {a})
    for i, c in enumerate(w):
        o |= {w[:i] + x + w[i + 1:] for x in M.get(c, ())}
        if c in 'nlk' and (i + 1 == len(w) or w[i + 1] == 's'): o.add(w[:i] + w[i + 1:]); o |= {w[:i] + x + w[i + 1:] for x in 'nlk'}
    return sorted(o)
def phones(w, di):
    o = []; i = 0; first = True
    while i < len(w):
        v = di.get(w[i:i + 2]); n = 2 if v else 1
        if (v or w[i] in 'ieaou') and first: o.append('ˈ'); first = False
        o += v or SAY.get(w[i], [w[i]]); i += n
    return o
class Voice:
    def __init__(s, model, config):
        import onnx
        C = json.load(open(config, encoding='utf8')); s.ids = C['phoneme_id_map']; s.rate = C['audio']['sample_rate']; m = onnx.load(model); d = next(n for n in m.graph.node if n.op_type == 'Ceil')         # the duration of each sound
        m.graph.output.append(onnx.helper.make_tensor_value_info(d.output[0], onnx.TensorProto.FLOAT, None)); o = ort.SessionOptions(); o.intra_op_num_threads = 1; s.net = ort.InferenceSession(m.SerializeToString(), o)
    def say(s, ph, noise=0., length=1.):
        """-> samples, [(sound, start, end)]"""
        ids = [1, 0]; tag = [None, None]
        for k, p in enumerate(ph): ids += [s.ids[p][0], 0]; tag += [k, k]
        ids.append(2); tag.append(None); a, w = s.net.run(None, {'input': np.array([ids], np.int64), 'input_lengths': np.array([len(ids)], np.int64), 'scales': np.array([noise, length, noise * .66], np.float32)})
        t = np.concatenate([[0], np.cumsum(w.reshape(-1))]) * 256; J = [[j for j, x in enumerate(tag) if x == k] for k in range(len(ph))]; return a.squeeze(), [(p, int(t[j[0]]), int(t[j[-1] + 1])) for p, j in zip(ph, J)]
def main():
    A = argparse.ArgumentParser(); A.add_argument('out'); [A.add_argument('--' + x, required=True) for x in ('voice', 'config', 'recogniser', 'vocab')]; A.add_argument('--part', default='0/1'); A.add_argument('--only'); a = A.parse_args(); part, parts = map(int, a.part.split('/'))
    V = Voice(a.voice, a.config); H = Recogniser(a.recogniser, a.vocab); T = {}; R = V.rate; [os.makedirs(f'{a.out}/{k}', exist_ok=True) for k in 'cm']; done = {(r['u'], r['k']) for f in glob.glob(f'{a.out}/log*.jsonl') for r in map(json.loads, open(f))}; log = open(f'{a.out}/log{part}.jsonl', 'a')
    for u in a.only.split(',') if a.only else UNITS[part::parts]:
        for k in 'cm':
            if (u, k) in done or k == 'm' and u not in WORDS and u not in EXTRA: continue
            best = None; rivals = SYL if u in F.SYLLABLES else INNER if u in INNER else near(u); tries = [(0, 0), (0, .35), (0, .5)] + ([(1, 0), (2, 0), (1, .35)] if any(d in u for d in DI[0]) else [])
            for n, (pre, post, x, y) in enumerate(CARRIERS[k]):
                key = (n, k, 's' if rivals is SYL else 'i' if rivals is INNER else u); T.setdefault(key, None); T[key] = T[key] or table(rivals, x, y)
                for d, noise in tries:
                    s, seg = V.say(pre + phones(u, DI[d]) + post, noise, 1.1 if k == 'c' else 1.5); w = seg[len(pre):len(seg) - len(post)]; order, sc = ranked(*H.listen(s[seg[max(0, len(pre) - 3)][1]:len(s) if k == 'c' else seg[-3][2]], R), T[key]); r = order.index(u) + 1; m = float(sc[u] - max(v for x2, v in sc.items() if x2 != u))
                    if best is None or (r, -m) < best[:2]: best = (r, -m, order[0], s, w)
                    if r == 1 and m > .3: break
                if best[0] == 1: break
            r, m, top, s, w = best; i, j = w[0][1], w[-1][2]
            if k == 'c': i = max(0, i - int(.015 * R)); j = min(len(s), j + int(.06 * R))
            x = np.clip(s[i:j], -1, 1).copy(); f = int(.004 * R); g = int((.02 if k == 'c' else .006) * R); x[:f] *= np.linspace(0, 1, f); x[-g:] *= np.linspace(1, 0, g)
            with wave.open(f'{a.out}/{k}/{u}.wav', 'wb') as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(R); o.writeframes((x * 32767).astype('<i2').tobytes())
            log.write(json.dumps(dict(u=u, k=k, rank=r, margin=round(-m, 2), top=top, dur=round(len(x) / R, 3))) + '\n'); log.flush()
if __name__ == '__main__': main()
