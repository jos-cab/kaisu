"""Writes dictionary/dictionary.json, the whole dictionary in one file for other programs, from the CSV files.   --check  writes nothing and fails if it is out of date"""
import json, os, sys
RA = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, RA); sys.dont_write_bytecode = True
from kaisu import text
from kaisu.lexicon import roots, compounds
from kaisu.phonology import PERSONS, TENSES
CLASSES = dict(T='thing', E='event', Q='quality', P='link word', K='quantity or pointer', N='number', A='adverb', D='circumstance', I='interjection', C='conjunction', M='mark', O='former', W='question word', X='negation')
FRAMES = dict(i='alone; with an object, the subject makes the object do it', t='an object', d='a receiver and an object', c='a complete sentence', v='another event of the same subject', w='a sentence that is the effect', b='a quality, thing or event that completes it', m='the place it goes to, or what for', q='an indirect question')
def build():
    R, C = roots(), compounds(); rel = lambda r, s: [x[1:] for x in r['related'].split() if x[0] == s]
    words = [dict(id=r['id'], word=r['form'], pronunciation=r['pronunciation'], syllables=int(r['syllables']), type='root', **{'class': r['class']}, frame=list(r['frame']), field=r['field'], definition=dict(en=r['definition_en'], es=r['definition_es']), meanings=dict(en=[r['id'].replace('_', ' ')], es=[x.strip() for x in r['gloss_es'].replace(';', ',').split(',')]),
        example=dict(kaisu=text.write(r['example_gloss']), gloss=r['example_gloss'], en=r['example_en'], es=r['example_es']), near=rel(r, '~'), opposite=rel(r, '!'), uses_per_million=float(r['per_million'])) for r in R.values()]
    words += [dict(id=c['id'], word=c['form'], pronunciation=f"/{text.pronounce(c['id'])}/", syllables=int(c['syllables']), type='compound', **{'class': c['class']}, parts=c['id'].split('-'), meanings=dict(en=[x.strip() for x in c['gloss_en'].split(',')], es=[x.strip() for x in c['gloss_es'].split(',')]), **(dict(definition=dict(en=c['definition_en'], es=c['definition_es'])) if c['definition_en'] else {})) for c in C.values()]
    grid = [dict(word=p + v, id=(p + v).upper(), person=PERSONS[p], tense=TENSES[v]) for p in PERSONS for v in TENSES]
    return json.dumps(dict(language='Kaisu', version=open(RA + '/VERSION').read().strip(), counts=dict(roots=len(R), compounds=len(C), person_and_tense=len(grid)), classes=CLASSES, frames=FRAMES, person_and_tense=grid, words=words), ensure_ascii=False, indent=1) + '\n'
def main():
    d = RA + '/dictionary/dictionary.json'; t = build()
    if '--check' in sys.argv: ok = os.path.exists(d) and open(d, encoding='utf8').read() == t; print('dictionary.json', 'up to date' if ok else 'OUT OF DATE'); return 0 if ok else 1
    open(d, 'w', encoding='utf8').write(t); print('dictionary.json written'); return 0
if __name__ == '__main__': sys.exit(main())
