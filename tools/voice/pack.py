"""Packs the takes of the voice (one WAV each, made by tools/voice/make.py) into the files that the site loads: one MP3 per first consonant and vowel, and an index.
   python3 tools/voice/pack.py <folder with c/ and m/ and log files>        needs ffmpeg and numpy
Each file starts with a tick at 60 ms. Decoders add a different silence at the start of an MP3; the tick tells the player where zero is."""
import collections, glob, json, os, subprocess, sys, wave
import numpy as np
RA = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); SRC, OUT = sys.argv[1], f'{RA}/site/audio'; SR = 22050
def read(f):
    with wave.open(f) as w: assert w.getframerate() == SR and w.getnchannels() == 1; return np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float32) / 32768
def level(x):
    """same loudness in the loud part of every take, never clipped"""
    n = int(.02 * SR); e = np.array([np.sqrt(np.mean(x[i:i + n] ** 2)) for i in range(0, max(1, len(x) - n), n // 2)]); top = np.sqrt(np.mean(np.sort(e)[-max(1, len(e) // 3):] ** 2)) or 1; g = .16 / top; return x * min(g, .93 / (np.abs(x).max() or 1))
ix = {}; shards = collections.defaultdict(list)
for k in 'cm':
    for f in sorted(glob.glob(f'{SRC}/{k}/*.wav')): u = os.path.basename(f)[:-4]; shards[u[0] + next(x for x in u if x in 'ieaou')].append((u, k, level(read(f))))
files = {}
for key, L in sorted(shards.items()):
    tick = np.zeros(int(.4 * SR), np.float32); a = int(.06 * SR); tick[a:a + 3] = (.9, -.9, .4); o = [tick]; t = len(tick)
    for u, k, x in sorted(L, key=lambda e: (e[0], e[1])): ix.setdefault(u, {})[k] = [round(t / SR, 4), round(len(x) / SR, 4)]; gap = np.zeros(int(.05 * SR), np.float32); o += [x, gap]; t += len(x) + len(gap)
    pcm = (np.clip(np.concatenate(o), -1, 1) * 32767).astype('<i2').tobytes(); p = f'{OUT}/{key}.mp3'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-map_metadata', '-1', '-c:a', 'libmp3lame', '-b:a', '56k', '-fflags', '+bitexact', '-flags:a', '+bitexact', p], input=pcm, check=True); files[key] = os.path.getsize(p)
log = {}
for f in sorted(glob.glob(f'{SRC}/log*.jsonl')) + sorted(glob.glob(f'{SRC}/second*.jsonl')):
    for l in open(f): r = json.loads(l); log[r['u'], r['k']] = {**log.get((r['u'], r['k']), {}), **{q: r[q] for q in ('rank', 'top')}}
def share(k, n): r = [v['rank'] for (u, q), v in log.items() if q == k]; return round(sum(x <= n for x in r) / len(r), 3)
doubt = sorted(u for (u, k), v in log.items() if k == 'c' and v['rank'] > 5)
json.dump(dict(version=1, rate=SR, files=files, units=dict(sorted(ix.items()))), open(f'{OUT}/index.json', 'w'), separators=(',', ':'))
json.dump(dict(note='Automatic check with a phoneme recogniser (wav2vec2, espeak phonemes): position of the intended unit among all units of its kind. The best of several takes was kept, so these figures are optimistic. Nobody has listened to them as part of a study.', takes=len(log), alone={f'top{n}': share('c', n) for n in (1, 3, 5, 10)}, inside_a_phrase={f'top{n}': share('m', n) for n in (1, 3, 5, 10)}, doubtful=doubt), open(f'{OUT}/check.json', 'w'), indent=1, ensure_ascii=False)
print(len(log), 'takes', len(files), 'files, the largest', max(files.values()) // 1024, 'KB,', 'total', sum(files.values()) // 1024, 'KB'); print(open(f'{OUT}/check.json').read()[:1200])
