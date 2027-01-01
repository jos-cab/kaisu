"""Prepares the materials of the tests with people in human-tests/materials/. Plan: docs/en/human-tests.md.
Everything comes out of the official dictionary, grammar and corpus, with a fixed seed. It holds NO answers from anyone: the answer columns are empty.
The sheets are in Spanish, the language of the first planned participants."""
import csv, os, random, sys
RA = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, RA); sys.dont_write_bytecode = True
from kaisu import phonology as F, grammar as G, text, names
from kaisu.lexicon import roots, compounds
from kaisu.script import drawing
FU, MA = RA + '/human-tests/source/', RA + '/human-tests/materials/'; Z = random.Random(20270101); R = roots()
def filas(n): return [l.rstrip('\n').split('|') for l in open(FU + n, encoding='utf8') if l.strip() and l[0] != '#']
def guarda(n, cab, fs):
    with open(MA + n, 'w', encoding='utf8', newline='') as f: w = csv.writer(f, lineterminator='\n'); w.writerow(cab); w.writerows(fs)
    print(f'{n}: {len(fs)}')
VAL = {r['form'] for r in roots().values()} | set(F.GRID)
def dichas(g): return [w for w, _ in text.spoken_words(g)]
def ok(g): return all(G.parse(o)[0] for o in G.sentences(g))
def corpus(n, c): return {l.split('\t')[0]: l.rstrip('\n').split('\t')[c] for l in open(f'{RA}/tests/corpus/{n}.tsv', encoding='utf8') if l.strip() and l[0] != '#'}
def main():
    os.makedirs(MA + 'signos', exist_ok=True); W = list(R.values()); uno = [r for r in W if r['syllables'] == '1']; dos = [r for r in W if r['syllables'] == '2']
    # 1. pronunciación: lista corta que cubre cada consonante, grupo, vocal, diptongo y final al menos dos veces
    def rasgos(p): return {x for s in F.syllabify(p) for o, g, v, f in [F.parts(s) if s[0] != 's' else ('s', '') + ((s[1:3], s[3:]) if s[1:3] in F.DIPHTHONGS else (s[1], s[2:]))] for x in (o, o + g if g else o, 'V' + v, 'F' + f)}
    falta = {x: 2 for r in W for x in rasgos(r['form'])}; P = []; C = Z.sample(W, len(W))
    while any(v > 0 for v in falta.values()):
        r = max(C, key=lambda r: sum(falta[x] > 0 for x in rasgos(r['form']))); P.append(r); C.remove(r)
        for x in rasgos(r['form']): falta[x] -= 1
    guarda('01-pronunciacion.csv', 'n texto pronunciacion_esperada oido_por_evaluador_1 oido_por_evaluador_2'.split(), [[i + 1, r['form'], F.ipa(r['form']), '', ''] for i, r in enumerate(P)])
    # 2. parejas: todas las delicadas más frecuentes y otras tantas de control; y cortar el habla
    k = {}; [k.setdefault(F.weak_key(r['form']), []).append(r) for r in uno]; D = [(a, b) for v in k.values() for i, a in enumerate(v) for b in v[i + 1:]]
    D.sort(key=lambda p: -float(p[0]['per_million']) * float(p[1]['per_million'])); D = D[:60]; K = []
    while len(K) < 60:
        a, b = Z.sample(uno, 2)
        if F.weak_key(a['form']) != F.weak_key(b['form']): K.append((a, b))
    L = [(t, *(Z.sample(p, 2))) for t, ps in (('delicada', D), ('control', K)) for p in ps]; Z.shuffle(L)
    guarda('02a-parejas.csv', 'n tipo suena opcion_a opcion_b respuesta'.split(), [[i + 1, t, a['form'], *Z.sample([a['form'], b['form']], 2), ''] for i, (t, a, b) in enumerate(L)])
    gl = {**corpus('regression', 1)}; par = {**corpus('regression', 4)}; cot = [i for i in gl if len(text.write(gl[i]).split()) in range(4, 12) and '=' not in gl[i] and '"' not in gl[i] and len(G.sentences(gl[i])) == 1]
    def iguales(g): p = dichas(g); return any(F.merged(a, b) and a[:-1] in VAL for a, b in zip(p, p[1:]))
    I = [i for i in gl if iguales(gl[i]) and '=' not in gl[i] and '"' not in gl[i] and len(dichas(gl[i])) < 24]; print('con consonante repetida delicada:', len(I)); N = [i for i in cot if i not in I]; C2 = Z.sample(I, min(15, len(I))) + Z.sample(N, 15); Z.shuffle(C2)
    guarda('02b-cortar-el-habla.csv', 'n id tipo se_oye_seguido palabras respuesta'.split(), [[n + 1, i, 'consonante repetida' if i in I else 'control', ''.join(dichas(gl[i])), ' '.join(dichas(gl[i])), ''] for n, i in enumerate(C2)])
    # 3 y 4. comprensión, con y sin ruido: cuatro listas sin oraciones comunes
    res = [i for i in cot if i not in C2]; Z.shuffle(res)
    O = filas('sentences.txt'); assert len(O) == 100 and all(ok(g) for g, _ in O); O = sorted(Z.sample(O, 100), key=lambda x: F.count_syllables(''.join(dichas(x[0]))))      # listas igualadas en largo
    T = {k: [] for k in ('silencio', 'sin ruido', 'señal 5 dB por encima del ruido', 'señal igual al ruido')}; orden = ['silencio', 'silencio'] + list(T)[1:]
    for k in range(0, 100, 5): [T[c].append(x) for c, x in zip(Z.sample(orden, 5), O[k:k + 5])]
    cab = 'n lista texto significado_esperado respuesta_del_participante puntos_evaluador_1 puntos_evaluador_2'.split()
    for x in T.values(): Z.shuffle(x)
    guarda('03-comprension.csv', cab, [[n + 1, 'silencio', text.write(g), e, '', '', ''] for n, (g, e) in enumerate(T['silencio'])])
    guarda('04-comprension-con-ruido.csv', cab, [[n + 1, c, text.write(g), e, '', '', ''] for c in list(T)[1:] for n, (g, e) in enumerate(T[c])])
    # 5. ambigüedad percibida: oraciones en las que cabría más de una estructura sin la regla de unión
    A = [(G.parse(G.sentences(gl[i])[0]), i) for i in cot]; A = sorted([(n, i, a) for (n, a), i in A if n > 1], key=lambda x: x[1]); A = Z.sample(A, 24)
    guarda('05-ambiguedad.csv', 'n id texto estructuras_posibles significado_oficial primer_significado_que_entendio otros_que_noto seguridad_1_a_5'.split(), [[n + 1, i, text.write(gl[i]), k, par[i], '', '', ''] for n, (k, i, _) in enumerate(A)])
    # 6. curso y juicios
    sabe = set(); o = ['# Curso de seis sesiones', '', 'Se genera desde `human-tests/source/course.txt`. Cada oración usa solo palabras ya enseñadas.', '']
    for f in filas('course.txt'):
        if f[0] == 'L':
            v = f[3].split(); assert not sabe & set(v), sabe & set(v); sabe |= set(v)
            o += ['', f'## Sesión {f[1]}. {f[2]}', '', f'Gramática: secciones {f[4]}', '', '| Palabra | Significado |', '| --- | --- |'] + [f"| **{R[x]['form']}** | {R[x]['gloss_es']} |" for x in v] + ['', '**Oraciones**', '']
        else:
            assert f[1] and ok(f[0]), f; w = {x for x in f[0].replace('.', '').replace('?', '').replace('!', '').replace(',', '').split() if x not in text.GR}; assert w <= sabe, (f, w - sabe); o.append(f'- **{text.write(f[0])}** {f[1]}')
    open(MA + '06a-curso.md', 'w', encoding='utf8').write('\n'.join(o) + '\n'); print(f'06a-curso.md: {len(sabe)} palabras')
    J = filas('judgements.txt'); Z.shuffle(J)
    for b, g, r in J: assert (ok(g) == (b == 'bien')), g
    guarda('06b-juicios.csv', 'n texto regla correcta respuesta'.split(), [[n + 1, text.write(g), r, b, ''] for n, (b, g, r) in enumerate(J)])
    # 7. producción
    guarda('07-produccion.csv', 'n situacion transcripcion silabas segundos lo_que_entendio_el_companero logrado_0_1_2 reglas_falladas'.split(), [[n + 1, x[0], '', '', '', '', '', ''] for n, x in enumerate(filas('situations.txt'))])
    # 8 y 9. lectura y dictado, con láminas en los signos propios
    LE = Z.sample(res, 50); fs = []
    for n, i in enumerate(LE[:30]):
        open(f'{MA}signos/{n + 1:02}.svg', 'w', encoding='utf8').write(drawing.svg(drawing.block(text.write(gl[i])))); fs.append([n + 1, i, f'signos/{n + 1:02}.svg', text.write(gl[i]), '', '', ''])
    guarda('08-lectura.csv', 'n id lamina texto_esperado lo_que_leyo segundos errores'.split(), fs)
    guarda('09-escritura.csv', 'n id se_dicta escrito_a_mano_archivo segundos leido_por_otra_persona errores'.split(), [[n + 1, i, text.write(gl[i]), '', '', '', ''] for n, i in enumerate(LE[30:])])
    # 10. palabras nuevas
    K = [k for k in compounds().values() if not k['id'].startswith('opp-')]; K = Z.sample(K, 30)
    guarda('10a-interpretar-compuestos.csv', 'n compuesto partes significado_fijado respuesta puntos'.split(), [[n + 1, k['form'], ' + '.join(R[u]['gloss_es'].split(',')[0] for u in k['id'].split('-')), k['gloss_es'], '', ''] for n, k in enumerate(K)])
    guarda('10b-crear-palabras.csv', 'n concepto compuesto_creado valido lo_que_entendio_otra_persona puntos'.split(), [[n + 1, x[0], '', '', '', ''] for n, x in enumerate(filas('concepts.txt'))])
    # 11. nombres
    N = list(csv.DictReader(open(RA + '/tests/names112.csv', encoding='utf8'))); N = Z.sample(N, 24); M = ['MI know {} .', '{} LA come .', 'MA see {} at city .', 'house of {} LI big .']; fs = []
    for n, r in enumerate(N):
        a = names.adapt(r['ipa']); g = M[n % 4].format((f'name_mark =={a.capitalize()} closer') if n // 4 % 2 else '==' + a.capitalize()); assert ok(g), g
        fs.append([n + 1, 'presentado' if n // 4 % 2 else 'sin presentar', ''.join(dichas(g)), a, r['name'], '', ''])
    guarda('11-nombres.csv', 'n condicion se_oye_seguido nombre_correcto nombre_original nombre_que_oyo lo_reconoce'.split(), fs)
    # 12. causa y relativas
    X = filas('cause-and-relatives.txt'); [(_ for _ in ()).throw(AssertionError(x)) for x in X if not ok(x[1])]; Z.shuffle(X)
    guarda('12-causa-y-relativas.csv', 'n tipo texto pregunta correcta respuesta'.split(), [[n + 1, t, text.write(g), p, c, ''] for n, (t, g, p, c) in enumerate(X)])
if __name__ == '__main__': main()
