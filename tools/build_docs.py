"""Builds docs/en and docs/es from docs/source. Every example is written as a gloss and comes out of the official dictionary and grammar:
  {{G: MI want water .}}  ->  **mi wal man.** `MI want water`      checked sentence, with its gloss
  {{T: MI want water .}}  ->  **mi wal man.**                      checked sentence
  {{P: MI want water .}}  ->  **mi wal man.** /mi wal man/         checked sentence, with its pronunciation
  {{D: MI want water .}}  ->  I-now · want · water                 word by word, in the language of the page
  {{W: water}}            ->  **man**                              single words
  {{I: water}}            ->  /man/                                their pronunciation
  {{V: already}}          ->  **nan** “already”                    a word with its meaning
  {{X: MI water want .}}  ->  ~~mi man wal.~~                      a mistake: the grammar must reject it
  {{N: pedɾo}}            ->  **Pedo**                             a name adapted from its pronunciation
  {{PHRASES: 2}}          ->  table of one level of examples/phrases.tsv
  {{DIALOGUES}}           ->  the dialogues of examples/dialogues.tsv
  {{MEANINGS}}            ->  the meanings that were reviewed, from dictionary/meaning-history.csv
  {{COUNT: tests}}        ->  a number taken from the repository: tests, roots, compounds
  [[grammar]]             ->  link to a page of the same language
  --check   writes nothing: fails if what is saved differs from what would be built"""
import csv, os, re, sys
RA = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, RA); sys.dont_write_bytecode = True
from kaisu import text, grammar as G, names
from kaisu.lexicon import roots, compounds
PAGES = dict(overview=('Overview', 'overview', 'El idioma en una página', 'panorama'), manual=('Learner’s manual', 'manual', 'Manual para aprender Kaisu', 'manual'), phonology=('Phonology', 'phonology', 'Fonología', 'fonologia'), grammar=('Grammar', 'grammar', 'Gramática', 'gramatica'),
    words=('Words, names, and numbers', 'words', 'Palabras, nombres y números', 'palabras'), dictionary=('Dictionary guide', 'dictionary', 'Guía del diccionario', 'diccionario'), full=('Full dictionary', 'full-dictionary', 'Diccionario completo', 'diccionario-completo'),
    writing=('Writing', 'writing', 'Escritura', 'escritura'), decisions=('Decisions', 'decisions', 'Decisiones', 'decisiones'), validation=('Validation', 'validation', 'Validación', 'validacion'), human=('Human test plan', 'human-tests', 'Pruebas con personas', 'pruebas-con-personas'), sync=('Notion and GitHub', 'sync', 'Notion y GitHub', 'sincronizacion'),
    contributing=('Contributing', 'contributing', 'Contribuir', 'contribuir'), translator=('Inside the translator', 'translator', 'El traductor por dentro', 'traductor'), voice=('The voice', 'voice', 'La voz', 'voz'), website=('The website', 'website', 'El sitio', 'sitio'))
PER = dict(en=dict(M='I', T='you', L='he/she/it', D='we', G='they', C='that'), es=dict(M='yo', T='tú', L='él/ella', D='nosotros', G='ellos', C='que'))
OBJ = dict(en=dict(M='me/my', T='you/your', L='him/her/it', D='us/our', G='them', C='that'), es=dict(M='me/mi', T='te/tu', L='lo/su', D='nos/nuestro', G='los/su', C='que'))
TEN = dict(en=dict(I='now', A='past', U='future', E='would'), es=dict(I='ahora', A='pasado', U='futuro', E='condicional'))
LABEL = dict(es=dict(q='¿?', closer='cierre', name_mark='nombre:', of='de', opp='contrario', like_v='gustar', right_side='derecha', lie_down='acostarse', pl='varios', nth='orden'), en=dict(q='(question)', closer='(close)', name_mark='(name)', opp='opposite', like_v='like', right_side='right', lie_down='lie down', pl='several', nth='(order)'))
def sentences_ok(g):
    o = G.sentences(g); return bool(o) and all(G.parse(x)[0] for x in o)
def meaning(i, l):
    if i in LABEL[l]: return LABEL[l][i]
    return re.sub(r'\s*\(.*?\)', '', roots()[i]['gloss_es']).split(',')[0].split(';')[0] if l == 'es' else i.replace('_', ' ')
def word_by_word(g, l):
    o = []
    for t in g.split():
        if t in '.,?!:;"()': continue
        if t in text.GR: p, v = t[0], t[1]; o.append(OBJ[l][p] if v == 'O' and p != 'C' else PER[l][p] + ('' if v == 'O' else '-' + TEN[l][v]))
        elif t[0] == '=': o.append(t.strip('='))
        else: o.append('-'.join(u.strip('=') if u[0] == '=' else meaning(u, l) for u in t.split('-')))
    return ' · '.join(o)
def rows(f): return list(csv.DictReader(open(f'{RA}/examples/{f}.tsv', encoding='utf8'), delimiter='\t', quoting=csv.QUOTE_NONE))
def note(s): return re.sub(r'\{(\w+)\}', lambda m: text.write(m[1]), s)
def need(g, where):
    try: ok = sentences_ok(g)
    except G.GlossError: ok = False
    if not ok: raise SystemExit(f'{where}: the grammar rejects {g}')
    return text.write(g)
def phrases(n, l):
    h = ('Kaisu', 'Español', 'Palabra por palabra', 'Por qué') if l == 'es' else ('Kaisu', 'English', 'Word by word', 'Why'); o = ['| ' + ' | '.join(h) + ' |', '| --- | --- | --- | --- |']
    for r in rows('phrases'):
        if r['level'] == str(n): o.append(f"| **{need(r['gloss'], 'phrases.tsv')}**<br>/{spoken(r['gloss'])}/ | {r[l]} | {word_by_word(r['gloss'], l)} | {note(r['note_' + l])} |")
    return '\n'.join(o)
def dialogues(l):
    o = []; last = None; h = ('Quién', 'Kaisu', 'Español', 'Palabra por palabra') if l == 'es' else ('Who', 'Kaisu', 'English', 'Word by word')
    for r in rows('dialogues'):
        if r['dialogue'] != last: last = r['dialogue']; o += ([''] if o else []) + [f"### {r['title_' + l]}", '', '| ' + ' | '.join(h) + ' |', '| --- | --- | --- | --- |']
        o.append(f"| {r['speaker']} | **{need(r['gloss'], 'dialogues.tsv')}**<br>/{spoken(r['gloss'])}/ | {r[l]} | {word_by_word(r['gloss'], l)} |")
    return '\n'.join(o)
def spoken(g): return text.pronounce(g)
def count(k):
    if k == 'roots': return len(roots())
    if k == 'compounds': return len(compounds())
    if k == 'tests': return sum(len(re.findall(r'^    def test', open(f'{RA}/tests/{f}', encoding='utf8').read(), re.M)) for f in os.listdir(RA + '/tests') if f.startswith('test_'))
    raise SystemExit('unknown count ' + k)
def meanings(l):
    T = dict(es=('| Compuesto | Antes | Después | Conclusión | Por qué | Decisión |', dict(corrected='Corregido', kept='Conservado', pending='Pendiente', decided='Decidido')), en=('| Compound | Spanish before | Spanish after | Conclusion | Why | Decision |', dict(corrected='Corrected', kept='Kept', pending='Pending', decided='Decided')))[l]
    return '\n'.join([T[0], '| --- | --- | --- | --- | --- | --- |'] + [f"| **{h['form']}** | {h['es_before']} | {h['es_after']} | {T[1][h['result']]}, {h['version']} | {h['reason_' + l]} | {h['decision']} |" for h in csv.DictReader(open(RA + '/dictionary/meaning-history.csv', encoding='utf8'))])
def piece(k, x, l, f):
    if k == 'N': return '**' + names.adapt(x).capitalize() + '**'
    if k == 'PHRASES': return phrases(x, l)
    if k == 'COUNT': n = count(x); return str(n) if n < 1000 else f'{n:,}'.replace(',', '.' if l == 'es' else ',')
    if k == 'D': need(x, f); return word_by_word(x, l)
    if k == 'I': return f'/{spoken(x)}/'
    if k == 'W': return f'**{text.write(x)}**'
    if k == 'V': return f'**{text.write(x)}** «{meaning(x, l)}»' if l == 'es' else f'**{text.write(x)}** “{x.replace("_", " ")}”'
    if k == 'X':
        try: ok = sentences_ok(x)
        except G.GlossError: ok = False
        if ok: raise SystemExit(f'{f}: the grammar ACCEPTS an example given as a mistake: {x}')
        return f'~~{text.write(x)}~~'
    t = need(x, f); return f'**{t}**' + (f' `{x.rstrip(" .")}`' if k == 'G' else f' /{spoken(x)}/' if k == 'P' else '')
def link(m, l):
    k = m[1]; label = None
    if '|' in k: k, label = k.split('|', 1)
    a = ''
    if '#' in k: k, a = k.split('#', 1); a = '#' + a
    if k not in PAGES: raise SystemExit('unknown page ' + k)
    p = PAGES[k]; return f'[{label or (p[2] if l == "es" else p[0])}]({p[3] if l == "es" else p[1]}.md{a})'
def render(s, l, f):
    s = s.replace('{{DIALOGUES}}', dialogues(l)).replace('{{MEANINGS}}', meanings(l)); s = re.sub(r'\{\{([A-Z]+):\s*(.*?)\s*\}\}', lambda m: piece(m[1], m[2], l, f), s); return re.sub(r'\[\[(.+?)\]\]', lambda m: link(m, l), s)
CLASS = dict(en=dict(T='thing', E='event', Q='quality', N='number', D='circumstance', A='adverb', P='link', C='conjunction', K='quantity', W='question', I='interjection', O='former', M='mark', X='negation'), es=dict(T='cosa', E='evento', Q='cualidad', N='número', D='circunstancia', A='adverbio', P='enlace', C='conjunción', K='cantidad', W='pregunta', I='interjección', O='formador', M='marca', X='negación'))
def full(l):
    """the whole dictionary as a page, in the alphabetical order of the language"""
    R, C, es = roots(), compounds(), l == 'es'; f = lambda x: R[x[1:]]['form'] if x[1:] in R else x[1:]
    o = ['# Diccionario completo' if es else '# Full dictionary', '', 'Generado desde `dictionary/`. Cómo leerlo: [[dictionary]]. En «Relacionadas», ~ es cercana y ! es opuesta.' if es else 'Generated from `dictionary/`. How to read it: [[dictionary]]. Under “Related”, ~ is near and ! is opposite.', '', f'## {"Raíces" if es else "Roots"} ({len(R)})', '', '| Palabra | Suena | Clase y marco | Español | Definición | Ejemplo | Relacionadas |' if es else '| Word | Sound | Class and frame | Gloss | Definition | Example | Related |', '| --- | --- | --- | --- | --- | --- | --- |']
    for r in sorted(R.values(), key=lambda r: r['form']): o.append(f"| **{r['form']}** | {r['pronunciation']} | {CLASS[l][r['class']]}{' ' + r['frame'] if r['frame'] else ''} | {r['gloss_es'] if es else r['id'].replace('_', ' ')} | {r['definition_es'] if es else r['definition_en']} | {text.write(r['example_gloss'])} — {r['example_es'] if es else r['example_en']} | {', '.join(x[0] + f(x) for x in r['related'].split())} |")
    o += ['', f'## {"Compuestos fijados" if es else "Fixed compounds"} ({len(C)})', '', '| Palabra | Partes | Español |' if es else '| Word | Parts | English |', '| --- | --- | --- |'] + [f"| **{r['form']}** | {' + '.join(meaning(u, l) for u in r['id'].split('-'))} | {r['gloss_es'] if es else r['gloss_en']}{'. ' + (r['definition_es'] if es else r['definition_en']) if r['definition_es'] else ''} |" for r in sorted(C.values(), key=lambda r: r['form'])]
    return '\n'.join(o) + '\n'
def build():
    """(path, text) of every page"""
    for l in ('en', 'es'):
        col = 3 if l == 'es' else 1
        for k, p in PAGES.items():
            if k == 'full': s = full(l); f = 'full'
            else: f = f'docs/source/{l}/{p[col]}.md'; s = open(f'{RA}/{f}', encoding='utf8').read()
            yield f'docs/{l}/{p[col]}.md', render(s, l, f)
def main():
    check = '--check' in sys.argv; bad = n = 0
    for p, t in build():
        d = f'{RA}/{p}'; n += 1
        if check:
            if not os.path.exists(d) or open(d, encoding='utf8').read() != t: bad += 1; print('DIFFERENT', p)
        else: open(d, 'w', encoding='utf8').write(t)
    print(n, 'pages', 'checked' if check else 'built'); return bad
if __name__ == '__main__': sys.exit(1 if main() else 0)
