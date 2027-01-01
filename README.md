# Kaisu

**A compact and regular constructed language.** /kai̯.su/, “KYE-soo”.

*Kaisu* is a word of the language: “clear, obvious”. Version 1.0.3, 1 January 2027.

**→ [jos-cab.github.io/kaisu](https://jos-cab.github.io/kaisu/)** — course, dictionary, translator and voice. The course and the tools are in Spanish; the [documents](https://jos-cab.github.io/kaisu/en/) are also in English.

```
mi wal man.                 I want water.
ti tak mo hjan?             Do you hear me?
pak co ma tel, li lai.      The book that I read is good.
```

![Kaisu in its own script: “I want my friend to go to the city.”](script-assets/examples/01-sentence.png)

| To… | Go to |
| --- | --- |
| **Learn it from zero** | [Course in twelve lessons, with sound](https://jos-cab.github.io/kaisu/aprender/), in Spanish · [Manual in English](docs/en/manual.md) |
| **See it in two minutes** | [The language on one page](docs/en/overview.md) · [en español](docs/es/panorama.md) |
| **Look up a word** | [Dictionary with sound](https://jos-cab.github.io/kaisu/diccionario/) · [Full dictionary](docs/en/full-dictionary.md) · [en español](docs/es/diccionario-completo.md) · [JSON](dictionary/dictionary.json) |
| **Translate from and to Spanish** | [Translator](https://jos-cab.github.io/kaisu/traductor/), or download [`kaisu.html`](tools/translator/) to use it without the site |
| **Compare it with other languages** | [Report](benchmarks/REPORT.md) |
| **Take part** | [Contributing](docs/en/contributing.md): errors, words, grammar, experiments, code |

## Status

Design, dictionary, grammar, script and tools are complete and checked by programs. **No person has learned or spoken Kaisu yet.** How easy it is to learn, hear and read is not known; there is a [test plan](docs/en/human-tests.md) with its materials ready. The [validation page](docs/en/validation.md) says what has been checked and what has not.

## Ideas behind it

1. **Coherent first, short second.** No exceptions, even where one would save a syllable.
2. **Common words are short.** The 340 most used roots have one syllable; the other 283 have two.
3. **Say only what matters.** Plural, gender and definiteness are said when they are needed.
4. **You can hear where words end.** No pause or stress is needed to divide speech.
5. **No claims without evidence.** Results against the language are published too.

Kaisu was born for a work of fiction.

## The language in brief

**Sounds.** Consonants `p b t d k g m n l s h c j w`, vowels `a e i o u`. Each letter always sounds the same: `c` as in *church*, `j` as in *yes*. No tones. [Phonology](docs/en/phonology.md)

**Words never change.** No conjugation, declension or agreement. One syllable says who and when:

| | now | before | later | would |
| --- | --- | --- | --- | --- |
| I | mi | ma | mu | me |
| you | ti | ta | tu | te |
| he, she, it | li | la | lu | le |

**Order is fixed:** who, what they do, to what. What describes goes behind. [Grammar](docs/en/grammar.md)

| Kaisu | Word by word | English |
| --- | --- | --- |
| mansai ton hensain. | dog · eat · meat | The dog eats meat. |
| jen hwal mo. | house · big · my | my big house |
| ma joi wok lo. | I-before · not · see · him | I did not see him. |
| hjak ti wau? | where · you-now · go | Where are you going? |
| jak li holsuk, di tan je jen. | if · it-now · rain, we-now · stay · at · house | If it rains, we stay at home. |

**Writing.** Latin letters are the official form. There is also a script of its own, in which each syllable is a column: consonant on top, vowel below. It comes with a font. [Writing](docs/en/writing.md)

![The signs of the script](script-assets/charts/1-signs-en.png)

## How compact is it?

218 meanings against published human translations. Negative is shorter.

| Kaisu against | Syllables | Individual sounds | Written characters |
| --- | ---: | ---: | ---: |
| English | −13 % | −2 %, no clear difference | −14 % |
| Spanish | −39 % | −24 % | −20 % |
| Mandarin Chinese | −20 % | −12 % | **+162 %** |
| Turkish | −38 % | −22 % | −13 % |
| Vietnamese | −10 % | −7 % | −17 % |
| Esperanto | −37 % | −22 % | −15 % |

It gains most in negations and least in questions and short commands. The Kaisu side was translated by the AI that designed it, and fewer syllables does not prove faster or clearer speech. [Results, method and limits](benchmarks/REPORT.md).

## Use the tools

Python 3.11 or later. Nothing to install.

```
python3 -m kaisu search water                 look up a word
python3 -m kaisu write "MI want water ."      from gloss to Kaisu, with pronunciation
python3 -m kaisu read "mi wal man."           word by word
python3 -m kaisu check "mi wal man."          is it correct?
python3 -m kaisu split miwalman               divide speech without pauses
python3 tests/run.py                          every test
python3 site/build.py                         the website, in site/dist
```

## What is here

| Folder | Content |
| --- | --- |
| [`docs/`](docs/) | Manual and reference, in English and Spanish. Every example is checked by the grammar |
| [`dictionary/`](dictionary/) | 623 roots and 414 compounds, in CSV and JSON |
| [`rules/`](rules/) | Phonology, writing and grammar as data for other programs |
| [`kaisu/`](kaisu/) | The official implementation |
| [`examples/`](examples/) | Graded phrases and dialogues |
| [`tools/`](tools/) | Translator, voice, builders and dictionary synchronization |
| [`site/`](site/) | The website. [How it is made](docs/en/website.md) |
| [`benchmarks/`](benchmarks/) | Corpus, translations, data, scripts and report |
| [`script-assets/`](script-assets/) | Signs, font, charts |
| [`human-tests/`](human-tests/) | Materials for tests with people |
| [`tests/`](tests/) | Automatic tests |

To change something, read [CONTRIBUTING](CONTRIBUTING.md) and [where the official version of each thing is](docs/en/sync.md). A proposal is never part of the language until the author approves it. History: [CHANGELOG](CHANGELOG.md).

## Licence

- **Language and texts** (grammar, dictionary, manual, documents, signs): [CC BY 4.0](LICENSE-CONTENT).
- **Programs** (implementation, translator, site, tools, font): [MIT](LICENSE-CODE).
- **What applies to each folder**, and how to give credit: [LICENSES](LICENSES.md). Some data belong to others: [THIRD_PARTY](THIRD_PARTY.md).

Using Kaisu — speaking it, writing in it, teaching it — needs no licence at all.
