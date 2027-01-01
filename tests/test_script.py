"""Column script 2.0: conversion, code, drawings that are read back, orientation and font (CLD-29, 37). Needs fontTools, Pillow, numpy and rsvg-convert."""
import os, random, shutil, tempfile, unittest
from common import *; from kaisu import text, phonology as F; from kaisu.script import codec, glyphs as GL
try: import numpy as np, fontTools, PIL; AYUDA = bool(shutil.which('rsvg-convert'))
except ImportError: AYUDA = False
class Code(unittest.TestCase):
    def test_signs(s): s.assertEqual(len(GL.SYLLABLES), 447 + 26); s.assertEqual(len(set(codec.COD.values()) | set(codec.DES.values()) | set(codec.FIN.values()) | set(codec.OTROS.values()) | set(codec.LARGOS.values())), len(codec.COD) + len(codec.DES) + len(codec.FIN) + len(codec.OTROS) + len(codec.LARGOS))
    def test_every_sign_is_distinct(s): s.assertEqual(len({tuple(GL.silaba(x).trazos) for x in GL.SYLLABLES}), len(GL.SYLLABLES))
    def test_whole_corpus(s):
        for f, i, g in corpus(*ALL):
            if i == 'X': continue
            t = text.write(g); S = codec.signs(t)
            with s.subTest(i=i): s.assertEqual(codec.validate(t), []); s.assertEqual(codec.text(S), t); s.assertEqual(codec.decode(codec.encode(S)), S)
    def test_rejects(s):
        for t in ('pesin kanan', 'mi  wal', 'mi wal ñu', 'ji', 'sa', '$ta', 'mi waL', 'tasokin'): s.assertTrue(codec.validate(t) or t == 'tasokin', t)
        s.assertTrue(codec.validate('tasokin'))
    def test_technical(s):
        for t in ('$ta = \\frac{−ke ± \\sqrt{ke^2 − 4 pa go}}{2 pa}$', '\\ce{2H2 + O2 -> 2H2O(l)}', '6.022e23', '−273.15', 'mi wal ‹Pedro›.'): s.assertEqual(codec.validate(t), [], t)
@unittest.skipUnless(AYUDA, 'needs fontTools, Pillow, numpy and rsvg-convert')
class Drawing(unittest.TestCase):
    def lee(s, t, giro=None, px=8):
        from kaisu.script import reader as L, drawing as B
        a = L.rasterizar(B.svg(B.block(t), px))
        if giro: return L.read(L.transformar(a, *giro))
        return codec.text(L._leer(a, L._grosor(a))[1])
    def test_all_syllables(s):
        S = sorted(F.SYLLABLES); t = '\n'.join(' '.join(S[i:i + 30]) for i in range(0, len(S), 30)) + '\n' + ' '.join('has' + r for r in F.rimes()); s.assertEqual(s.lee(t), t)
    def test_sentences(s):
        G = [g for f, i, g in corpus('blind') if len(g) < 90]; t = '\n'.join(text.write(g) for g in random.Random(4).sample(G, 25)); s.assertEqual(s.lee(t), t)
    def test_orientation(s):
        """the eight orientations follow from the signs themselves"""
        from kaisu.script import reader as L
        t = 'mi wal man, Hana li cau-cin.'
        for g in L.GIROS: o, p, S = s.lee(t, g); s.assertEqual((o, codec.text(S)), (g, t))
    def test_font(s):
        """the font, applied to the transcription, gives the same drawing as the program"""
        from kaisu.script import font, reader as L; from PIL import Image, ImageDraw, ImageFont, features
        if not features.check('raqm'): s.skipTest('Pillow without raqm')
        with tempfile.TemporaryDirectory() as d:
            r = d + '/f.ttf'; s.assertGreater(font.build(r), 700); f = ImageFont.truetype(r, 90, layout_engine=ImageFont.Layout.RAQM)
            V = random.Random(6).sample(sorted(F.SYLLABLES), 447); t = 'mi wal bjau mo wau main. Hana la caun lo pak nolsel-kau, hon twai wisan?'
            for x in [t] + [' '.join(V[i:i + 15]) for i in range(0, len(V), 15)]:
                im = Image.new('L', (int(f.getlength(x)) + 60, 190), 255); ImageDraw.Draw(im).text((30, 40), x, font=f, fill=0); a = 1 - np.asarray(im) / 255.; s.assertEqual(codec.text(L._leer(a, L._grosor(a))[1]), x)
if __name__ == '__main__': unittest.main()
