"""Counts the results of a test already done with people. It simulates nothing: without answers, it says so and ends.
  score.py filled.csv [more.csv ...] --expected COLUMN --answer COLUMN [--group COLUMN]     right = the answer equals what is expected
  score.py filled.csv --points COLUMN [--max 2] [--group COLUMN]                            mean of the points
Gives the percentage and its 95% interval (Wilson). Several answers of one person are not independent: with few people the real interval is wider."""
import argparse, collections, csv, math
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)); return (c - r) / d, (c + r) / d
def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('files', nargs='+'); [a.add_argument('--' + x) for x in ('expected', 'answer', 'group', 'points')]; a.add_argument('--max', type=float, default=2); a = a.parse_args()
    if not a.points and not (a.expected and a.answer): raise SystemExit('give --points, or --expected and --answer')
    col = a.points or a.answer; F = [r for f in a.files for r in csv.DictReader(open(f, encoding='utf8'))]; L = [r for r in F if (r[col] or '').strip()]
    if not L: print('There are no answers: the test has not been done.'); return
    G = collections.defaultdict(list)
    for r in L: v = float(r[col]) / a.max if a.points else float(' '.join(r[col].lower().split()) == ' '.join(r[a.expected].lower().split())); G['ALL'].append(v); a.group and G[r[a.group]].append(v)
    for g, v in G.items(): lo, hi = wilson(sum(v), len(v)); print(f'{g}: {100 * sum(v) / len(v):.1f} % [{100 * lo:.1f}, {100 * hi:.1f}], {len(v)} answers')
    if len(L) < len(F): print(f'{len(F) - len(L)} rows without an answer, not counted')
if __name__ == '__main__': main()
