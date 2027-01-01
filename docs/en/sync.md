# Notion and GitHub

The project lives in two places. Each kind of content has **one official version**; the other place links to it or holds a copy with a version.

| Content | Official version | Also in |
| --- | --- | --- |
| Decisions: approved, pending, replaced | Notion, **Decisions** database | GitHub, [summary](decisions.md) |
| Development, research, ideas | Notion | |
| Dictionary | Notion, **Dictionary** database | GitHub, `dictionary/`, with a version |
| Technical documents: phonology, grammar, words, writing, validation | GitHub, `docs/` | Notion, pages for reading |
| Learner's manual | Notion, in Spanish, for learning | GitHub, [Learner’s manual](manual.md), in Spanish and in English, generated from checked sources |
| Programs, translator, benchmarks and their data | GitHub | Notion, summary of results and a copy of the translator |
| History of versions | GitHub, commits and `CHANGELOG.md` | |
| Linguistic changes | Notion, **Decisions**, and `CHANGELOG.md` | |

## There is no automatic synchronization

GitHub and Notion are **not** connected by any program. A connection would need a key to the private Notion workspace stored in GitHub, and it could bring an unapproved proposal into the official version. Instead there is a short manual procedure, and a tool that finds differences.

What **is** automatic: on every push, GitHub runs the tests. They fail if an example is ungrammatical, if a page is out of date, if an official word form changes, or if the benchmark stops giving the same result.

## How a linguistic change enters

1. **Propose.** Create a record in Decisions with status *Proposed*. Nothing else changes.
2. **Approve.** The author approves it. Only then does it enter.
3. **Notion.** Update the Dictionary database or the page concerned.
4. **GitHub.** For the dictionary, export the database as CSV (••• › Export › CSV) and run:
   ```
   python3 tools/sync_dictionary.py export.csv
   python3 tools/sync_dictionary.py export.csv --apply --decision CLD-40
   ```
   The first shows the differences. The second applies them and **refuses to run without a decision number**. It never changes a form and never adds or removes a word: it lists those cases to be done by hand. For grammar, edit `kaisu/grammar.py`, `rules/rules.json` and `docs/source/`.
5. **Rebuild and test.**
   ```
   python3 tools/build_dictionary.py
   python3 tools/build_docs.py
   python3 tools/translator/build.py
   python3 tests/run.py
   ```
6. **Record.** Add a line to `CHANGELOG.md` with the decision number, raise `VERSION`, commit, and tag the version.
7. **Close.** In Notion, write the version in the decision, and replace the copy of the translator if it changed.

A new root also needs an example gloss and a Spanish definition, which the database does not hold.

## How to check that both agree

Export the database and run the first command of step 4. The answer must be `0 difference(s)`. On 1 January 2027 both held the same 623 roots and 414 compounds.

## Version numbers

`MAJOR.MINOR.PATCH`. **Major:** a correct text stops being correct. **Minor:** new words or rules; old texts are still correct. **Patch:** corrections of documents, examples or programs that change nothing in the language.

## Visibility

The repository is private. The author did not expressly authorize publishing the language, so making it public is a decision for the author alone. Before doing so, choose a licence and read `THIRD_PARTY.md`.
