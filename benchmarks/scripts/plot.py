#!/usr/bin/env python3
"""Draw results/figures/*.svg from results/summary.json. Standard library only. Kaisu is blue; the others are gray."""
import json, os
B = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); S = json.load(open(B + '/results/summary.json', encoding='utf8')); OUT = B + '/results/figures'
NAME = dict(kaisu='Kaisu', en='English', es='Spanish', zh='Mandarin', tr='Turkish', vi='Vietnamese', eo='Esperanto'); OTHER = ['vi', 'en', 'zh', 'eo', 'tr', 'es']
INK, SOFT, GRID, BLUE, GRAY, ORANGE = '#191919', '#666666', '#e6e6e6', '#257de0', '#b4b4b4', '#f47230'
pct = lambda x, d=0: f'{x:+.{d}%}'.replace('-', '−')
class Svg:
    def __init__(s, w, h, title, sub): s.w, s.h, s.o = w, h, []; s.title = title; s.text(24, 34, title, 18, INK, weight=600); s.text(24, 56, sub, 13, SOFT)
    def text(s, x, y, t, size=13, color=INK, anchor='start', weight=400): s.o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}">{t}</text>')
    def bar(s, x, y, w, h, c): r = min(4, w / 2); s.o.append(f'<path d="M{x:.1f} {y:.1f}h{w - r:.1f}a{r} {r} 0 0 1 {r} {r}v{h - 2 * r:.1f}a{r} {r} 0 0 1 -{r} {r}h-{w - r:.1f}z" fill="{c}"/>')
    def line(s, x1, y1, x2, y2, c=GRID, w=1): s.o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"/>')
    def save(s, n): os.makedirs(OUT, exist_ok=True); open(f'{OUT}/{n}.svg', 'w', encoding='utf8').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s.w} {s.h}" width="{s.w}" height="{s.h}" role="img" aria-label="{s.title}" font-family="system-ui, Helvetica, Arial, sans-serif"><rect width="{s.w}" height="{s.h}" fill="#ffffff"/>' + ''.join(s.o) + '</svg>\n')
def bars(g, x0, y0, width, title, values, fmt='{:.1f}'):
    g.text(x0, y0 - 12, title, 14, INK, weight=600); m = max(values.values()); lab = 78
    for i, (l, v) in enumerate(sorted(values.items(), key=lambda p: p[1])):
        y = y0 + i * 26; k = l == 'kaisu'; g.text(x0 + lab - 8, y + 13, NAME[l], 13, INK if k else SOFT, 'end', 600 if k else 400); w = (width - lab - 42) * v / m; g.bar(x0 + lab, y, w, 18, BLUE if k else GRAY); g.text(x0 + lab + w + 6, y + 13, fmt.format(v), 13, INK, weight=600 if k else 400)
def figure1():
    g = Svg(960, 320, 'Length of the same meaning in seven languages', f"Mean per expression, {S['items']} meanings. Shorter bars are more compact."); M = S['means']
    for i, (m, t) in enumerate((('syllables', 'Syllables'), ('phonemes', 'Phonemes'), ('chars', 'Written characters'))): bars(g, 24 + i * 312, 108, 296, t, M[m])
    g.save('1-mean-length')
def dots(g, x0, y0, width, title, m, lo, hi, step):
    X = lambda v: x0 + 84 + (v - lo) / (hi - lo) * (width - 84 - 48); g.text(x0, y0 - 30, title, 14, INK, weight=600); v = lo
    while v <= hi + 1e-9: g.line(X(v), y0 - 8, X(v), y0 + 26 * 6, SOFT if abs(v) < 1e-9 else GRID); g.text(X(v), y0 + 26 * 6 + 18, pct(v) if abs(v) > 1e-9 else '0%', 12, SOFT, 'middle'); v += step
    for i, l in enumerate(OTHER):
        d = S['all'][m][l]; y = y0 + i * 26 + 9; g.text(x0 + 76, y + 4, NAME[l], 13, SOFT, 'end'); a, b = d['ci']; c = BLUE if b < 0 else ORANGE if a > 0 else GRAY; g.line(X(a), y, X(b), y, c, 2); g.o.append(f'<circle cx="{X(d["diff"]):.1f}" cy="{y:.1f}" r="5" fill="{c}" stroke="#ffffff" stroke-width="2"/>'); g.o.append(f'<text x="{X(b) + 10:.1f}" y="{y + 4:.1f}" font-size="13" fill="{INK}" stroke="#ffffff" stroke-width="4" paint-order="stroke">{pct(d["diff"])}</text>')
def figure2():
    g = Svg(960, 320, 'Kaisu against each language', 'Difference in total length with its 95% interval. Left of zero, Kaisu is shorter (blue); right of zero, longer (orange); gray, no clear difference.')
    dots(g, 24, 120, 296, 'Syllables', 'syllables', -.6, .2, .2); dots(g, 336, 120, 296, 'Phonemes', 'phonemes', -.4, .2, .2); dots(g, 648, 120, 296, 'Written characters', 'chars', -1, 2, 1); g.save('2-differences')
def figure3():
    C = list(S['by_category']); g = Svg(760, 90 + 30 * len(C) + 60, 'Syllables by category', 'Kaisu against each language. Blue: Kaisu is shorter. Orange: longer.')
    for j, l in enumerate(OTHER): g.text(190 + j * 92 + 44, 92, NAME[l], 13, SOFT, 'middle')
    for i, c in enumerate(C):
        y = 102 + i * 30; g.text(178, y + 19, c.replace('_', ' '), 13, INK, 'end')
        for j, l in enumerate(OTHER):
            v = S['by_category'][c]['syllables'][l]['diff']; t = min(1, abs(v) / .5); base = (37, 125, 224) if v < 0 else (244, 114, 48); col = '#%02x%02x%02x' % tuple(round(240 + (b - 240) * (.12 + .88 * t)) for b in base)
            g.o.append(f'<rect x="{190 + j * 92:.0f}" y="{y}" width="90" height="28" rx="3" fill="{col}"/>'); g.text(190 + j * 92 + 45, y + 19, pct(v), 13, '#ffffff' if t > .62 else INK, 'middle')
    g.save('3-by-category')
def figure4():
    g = Svg(960, 320, 'What must be known to say all of it', f"Counted in the {S['items']} meanings. An indirect sign of learning cost: no learner has been tested."); L = S['learning_load']
    bars(g, 24, 108, 440, 'Different words or word forms', {l: L[l]['different_words'] for l in NAME}, '{:.0f}'); bars(g, 496, 108, 440, 'Different letters or characters', {l: L[l]['different_letters_or_characters'] for l in NAME}, '{:.0f}'); g.save('4-learning-load')
for f in (figure1, figure2, figure3, figure4): f()
print('figures written to', OUT)
