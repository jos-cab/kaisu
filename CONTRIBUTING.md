# Working on Kaisu

Thank you for looking. The full guide, with how to propose a word or a rule and how proposals are reviewed, is in **[Contributing](docs/en/contributing.md)** ([en español](docs/es/contribuir.md)). This page is the short version for people who change files.

## Two kinds of change

| Change | What it needs |
| --- | --- |
| **The language:** a word, a meaning, a rule, a sign | An approved decision (CLD) of the author **before** touching anything here. Start with a [proposal](https://github.com/jos-cab/kaisu/issues/new/choose) |
| Everything else: a document, a program, the site, a test, an example | Nothing else. Send a pull request |

**Proposal → experiment → accepted change → incorporated.** Only the last one is official Kaisu, and nothing moves from one state to the next automatically. The full procedure is in [Notion and GitHub](docs/en/sync.md).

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
| Translator | `tools/translator/src/` | `tools/translator/build.py` |
| Signs | `script-assets/spec/` | `tools/build_script_assets.py` |
| Website | `site/builder/`, `site/content/`, `site/css/`, `site/js/` | `site/build.py` |
| Voice | `site/js/voice/`, `tools/voice/` | `tools/voice/pack.py` |

Examples are written as a **gloss**, not in Kaisu: `{{G: MI want water .}}`. The program writes the Kaisu text and stops if the sentence is not correct. That way no example can be wrong or go out of date.

## Before sending

```
pip install -r requirements.txt     # optional: script and figures
python3 tests/run.py                # about 15 seconds
git commit -s                       # adds the Signed-off-by line
```

Node is needed for the translator and the site. GitHub runs the same tests on every push and pull request. Add a line to `CHANGELOG.md` if anything visible changes.

What you send stays under the licence of the file you change: [CC BY 4.0](LICENSE-CONTENT) for content, [MIT](LICENSE-CODE) for programs. There is no contributor agreement. [Why the sign-off line](docs/en/contributing.md#licence-of-what-you-contribute).
