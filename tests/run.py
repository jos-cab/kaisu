"""Runs every test file at the same time.   python3 tests/run.py"""
import glob, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
D = os.path.dirname(os.path.abspath(__file__))
def run(f): return f, subprocess.run([sys.executable, '-B', f], capture_output=True, text=True, timeout=600)
with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as ex: R = list(ex.map(run, sorted(glob.glob(D + '/test_*.py'))))
for f, r in R:
    L = r.stderr.strip().split('\n'); print(f'{os.path.basename(f):26s} {L[-1]}  {next((x for x in L if x.startswith("Ran")), "")}')
    if r.returncode: print(r.stderr[-4000:])
bad = sum(r.returncode != 0 for _, r in R); print('ALL CORRECT' if not bad else f'{bad} FILE(S) FAILED'); sys.exit(1 if bad else 0)
