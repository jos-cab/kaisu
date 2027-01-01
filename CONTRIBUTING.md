# Working on Kaisu

## Two kinds of change

| Change | What it needs |
| --- | --- |
| **The language:** a word, a meaning, a rule, a sign | An approved decision (CLD) in Notion **before** touching anything here |
| Everything else: a document, a program, a test, an example | Nothing else |

A proposal is never part of the official version. Put its number in the commit only once it is approved. The full procedure is in [Notion and GitHub](docs/en/sync.md).

## Rules that do not change

- The form of a word is never moved to another word, and a retired form is not reused.
- No result is improved by changing the language, and no meaning in which Kaisu loses is removed from the benchmark.
- Nothing is called tested by people until people have tested it.
- What was replaced is archived, not deleted.

## Where to edit

Edit the source, never the generated file.

| To change | Edit | Then run |
| --- | --- | --- |
| Dictionary | Notion, then `dictionary/*.csv` with `tools/sync_dictionary.py` | `tools/build_dictionary.py`, `tools/build_docs.py`, `tools/translator/build.py` |
| Documents and manual | `docs/source/`, in both languages. For the Spanish manual, Notion first | `tools/build_docs.py` |
| Phrases and dialogues | `examples/*.tsv` | `tools/build_docs.py` |
| Grammar | `kaisu/grammar.py`, `rules/rules.json`, `tools/translator/src/grammar.js` | `tools/build_docs.py`, `tools/translator/build.py` |
| Signs | `script-assets/spec/` | `tools/build_script_assets.py` |

Examples are written as a **gloss**, not in Kaisu: `{{G: MI want water . | Quiero agua.}}`. The program writes the Kaisu text and stops if the sentence is not correct. That way no example can be wrong or go out of date.

A new root: `tools/free_forms.py` lists the forms still free and how confusable each one is.

## Before committing

```
pip install -r requirements.txt     # optional: script and figures
python3 tests/run.py                # about 15 seconds
```

Node is needed for the translator tests. GitHub runs the same tests on every push. Add a line to `CHANGELOG.md` if anything visible changes.
