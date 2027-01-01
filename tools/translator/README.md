# Translator: Spanish ↔ Kaisu

It works by rules, not by a list of sentences. Use it on [the website](https://jos-cab.github.io/kaisu/traductor/), or open [`kaisu.html`](kaisu.html) in a browser: one file that needs no connection and sends nothing anywhere. It also holds the whole dictionary, with search by Kaisu, Spanish or English, a filter by category and the related words. The interface is in Spanish.

For each sentence it shows the Kaisu text, pronunciation, signs, every word with its role, the structure, the rules used, other possible readings, and whether the result was confirmed by reading it back.

From the command line, with [Node](https://nodejs.org):

```
node tools/translator/cli.js "El libro que leí es bueno."
node tools/translator/cli.js --es "mi wal man."
node tools/translator/cli.js --json "¿Dónde vive tu hermana?"
```

## What to expect

**It is a help for learners, not a reliable translator.** It was tested with 250 Spanish sentences from Tatoeba, of three to eight words, that were never used to improve it. The designer's AI judged every result once.

| | Sentences |
| --- | ---: |
| It declined and said what was missing | 149 of 250 |
| It translated | 101 of 250 |
| of those, right | **83 of 101 (82 %)** |
| “Verificada”: reading it back gives the same content | 77, of which 64 right (83 %) |
| “Sin verificar”: reading it back differs | 24, of which 19 right (79 %) |

So about one in five translations has something wrong, even though its grammar is correct, and “verificada” is not a guarantee. The judged sentences are in [`unseen-sample-1.0.1.tsv`](unseen-sample-1.0.1.tsv); those of version 1.0.0, in [`unseen-sample.tsv`](unseen-sample.tsv). The figures are those of the first pass, before seeing any result: five of these sentences give something else today, because the faults that they showed were corrected afterwards. One of the five was judged right and was not: it said “dinner” for “lunch”, as the dictionary then allowed (CLD-42).

With known texts it does better. These figures are **not** a measure of quality, because those sentences were used while building it:

| Text | Translated | Identical to the official version | Different | Declined |
| --- | ---: | ---: | ---: | ---: |
| Dictionary examples | 619 of 623 | 557 | 62 | 4 |
| Phrases of the manual | 100 of 104 | 73 | 27 | 4 |
| Short benchmark sentences | 130 of 202 | 68 | 62 | 72 |

“Different” is not always wrong: a sentence can have several good translations.

## What it guarantees

- Every Kaisu sentence it gives is accepted by the official grammar. A test checks it.
- It invents no word. When one is missing, it names it and stops.
- If the Spanish is ambiguous, it shows the options or says which one it took.
- From Kaisu to Spanish it analyses the sentence with the same grammar as the official program.

## What it cannot do

- Idioms, irony, long sentences with several nested clauses, and verbs that Kaisu expresses with a paraphrase.
- Choose well among the senses of a Spanish word when only the situation decides.
- Produce polished Spanish: the result from Kaisu is correct but literal, and it must guess gender and articles.
- English. There is no English translator.

## Files

| File | Content |
| --- | --- |
| `src/grammar.js` | The official grammar in JavaScript. A test compares it with `kaisu/grammar.py` |
| `src/spanish.js`, `lexicon-es.txt` | Analysis of Spanish and links between Spanish words and roots |
| `src/to-kaisu.js`, `src/to-spanish.js` | The two directions |
| `src/confirm.js` | Reading back |
| `src/semantics.js` | The meaning of a sentence, independent of any language |
| `src/engine.js` | The single entry point, and the gate that every engine must pass. See [Inside the translator](../../docs/en/translator.md) |
| `build.py` | Puts everything into `data.json` and `kaisu.html` |
| `evaluate.js` | Measures it with the known texts |

After changing the dictionary or anything in `src/`: `python3 tools/translator/build.py`, `node tools/translator/evaluate.js --write`, `python3 tests/run.py`.
