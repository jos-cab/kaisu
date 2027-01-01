"""The tool that compares Notion with the repository finds every difference and changes nothing without a decision."""
import contextlib, csv, io, os, sys, tempfile, unittest
from common import RA
sys.path.insert(0, RA + '/tools'); import sync_dictionary as S
def export(d, change=None, drop=0):
    R = [{**{c: '' for c in S.NEED}, **r} for r in (*S.official().values(), *S.official(True).values())]
    if change: R[5] = {**R[5], **change}
    R = R[:len(R) - drop]; f = d + '/export.csv'
    with open(f, 'w', encoding='utf-8-sig', newline='') as o: w = csv.DictWriter(o, S.NEED); w.writeheader(); w.writerows(R)
    return f
class Sync(unittest.TestCase):
    def setUp(s): s.t = tempfile.TemporaryDirectory(); s.addCleanup(s.t.cleanup)
    def test_equal(s): s.assertEqual(S.compare(export(s.t.name)), ([], len(S.official()) + len(S.official(True))))
    def test_finds_differences(s): D, _ = S.compare(export(s.t.name, {'Word': 'pol', 'Spanish': 'otra'}, 1)); s.assertEqual({x[2] for x in D}, {'Word', 'Spanish', 'only here'})
    def test_refuses_without_decision(s):
        f = export(s.t.name, {'Spanish': 'otra'}); before = open(RA + '/dictionary/roots.csv', 'rb').read(); sys.argv = ['x', f, '--apply']
        with s.assertRaises(SystemExit), contextlib.redirect_stdout(io.StringIO()): S.main()
        s.assertEqual(before, open(RA + '/dictionary/roots.csv', 'rb').read())
if __name__ == '__main__': unittest.main()
