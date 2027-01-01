"""Rebuilds the font (normal and wide), the charts, the examples and the table of codes from script-assets/spec/glyphs.json. Needs fontTools, rsvg-convert and woff2_compress."""
import csv, os, shutil, sys
RA = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, RA); sys.dont_write_bytecode = True
from kaisu import text; from kaisu.script import codec, drawing as B, font, charts
E = RA + '/script-assets/'; NOM = dict(esp='space between words', nl='new line', decimal='decimal point', e='power of ten', enf='emphasis (opens and closes)', tit='title', sub='subtitle', item='list item', nota='note mark', nom='a proper name begins')
TXT = dict(esp=' ', nl='\\n', decimal='.', enf='*', tit='# ', sub='## ', item='- ', nota='[^n]', nom='capital')
def flatten(p):
    """white background, so that the signs are seen on a dark page too"""
    from PIL import Image; a = Image.open(p).convert('RGBA'); b = Image.new('RGBA', a.size, 'white'); b.alpha_composite(a); b.convert('RGB').save(p)
def main():
    if not shutil.which('woff2_compress'): raise SystemExit('woff2_compress is missing: the web fonts would be out of date')
    for d in ('font', 'charts', 'examples'): os.makedirs(E + d, exist_ok=True)
    for a in (False, True): print('font', font.build(E + 'font/Columna-%s.ttf' % ('Amplia' if a else 'Regular'), a), 'glyphs')
    charts.generate(E + 'charts')
    EJ = [('00-language-name', text.write('language clear')), ('01-sentence', text.write('MI want friend MO go city .')), ('02-question', text.write('TI want water or food q ?')), ('03-name', text.write('name MO LI name_mark =Ana .')), ('04-original-name', 'mi wok ‹Pedro›.'), ('05-numbers', '−273.15 20579 50% 6.022e23'), ('06-algebra', '$ta = \\frac{−ke ± \\sqrt{ke^2 − 4 pa go}}{2 pa}$'), ('07-chemistry', '\\ce{2H2 + O2 -> 2H2O(l)}')]
    for n, t in EJ: assert not codec.validate(t), t; r = E + 'examples/' + n; open(r + '.svg', 'w', encoding='utf8').write(B.svg(B.block(t), 10, titulo=t)); B.to_png(r + '.svg', r + '.png'); flatten(r + '.png')
    with open(E + 'spec/codes.csv', 'w', encoding='utf8', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['class', 'sign', 'canonical_text', 'hex_code', 'optional_private_use'])
        for cl, D in (('consonant + vowel', codec.COD), ('glide', codec.DES), ('final', codec.FIN), ('other', codec.OTROS), ('block with length', codec.LARGOS)):
            for s, c in D.items(): w.writerow([cl, NOM.get(s, s), TXT.get(s, s), '%02X' % c, 'U+%X' % (codec.PUA + c) if cl != 'block with length' else ''])
    print('assets rebuilt')
if __name__ == '__main__': main()
