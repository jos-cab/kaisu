# Preregistration

Written on 2027-01-01, after drawing the sentences and reviewing that the six natural and planned languages say the same thing, and **before** translating any of them into Kaisu. Hashes of the frozen inputs are in `FROZEN.txt`.

## Question

Does Kaisu express the same meanings in less space and time than other languages, in which kinds of content, and at what cost?

## Languages and why

| Code | Language | Role |
| --- | --- | --- |
| es, en | Spanish, English | the two languages of the project |
| zh | Mandarin Chinese | isolating, logographic script |
| tr | Turkish | agglutinative: packs much grammar into one word |
| vi | Vietnamese | isolating; the densest per syllable of the languages usually compared |
| eo | Esperanto | planned language with the largest community |

## Corpus

- 14 categories. Target: 16 meanings each. Candidates found with a fixed pattern on the English text, shuffled with seed 20270101 (`scripts/sample_corpus.py`).
- Sentences used earlier to design or test the language are excluded.
- Exclusions are listed one by one in `corpus/review.tsv`, with codes D, I, M. They were decided without a Kaisu version. The first 16 that remain are used; if a category has fewer, it stays shorter.
- All translations except the Kaisu one are human and are used **as published**, including their imperfections.

## Kaisu translations

- Frozen dictionary and grammar 1.0. No word, rule or form may be added or changed because of this benchmark.
- One translation per item. It must be accepted by the official parser.
- The first version is kept in `corpus/kaisu-first-version.tsv`. Later corrections are allowed only for an error of meaning or grammar, never for length, and are logged.
- If a nuance is lost or needs a paraphrase, it is written in `corpus/translation-notes.tsv`. If a meaning cannot be expressed, the item is recorded as not expressible and no form is invented.
- He and she are both **l-**, unless the sentence contrasts two people.

## Measures

Reported separately. **There will be no single overall score.**

- **A. Written:** characters with and without spaces, words, mean per item. Kaisu is measured in its canonical Latin spelling, with numbers written as words, even where the other languages use digits. The column script is reported apart.
- **B. Spoken:** syllables, phonemes, mean per item. Tones are not counted as phonemes and are reported apart.
- **C. Communicative efficiency:** meaning per syllable, phoneme and character relative to English; share of grammatical words; agreement marks that repeat information; words per meaning; distinctions left to context.
- **D. Structure:** rules, exceptions, irregular forms seen in the corpus, structural ambiguity, and typological features from WALS.
- **E. Learning cost:** different word forms, words and characters needed to say the whole corpus; spelling regularity. Indirect measures: no learner has been tested.

**Primary outcome:** syllables and characters of Kaisu against each language, as the ratio of totals, with a 95 % bootstrap interval over items (10,000 resamples, seed 1). Secondary: the same by category, short against complex, and the share of items in which Kaisu is shorter.

## Expectations, written beforehand

1. Shorter than English, Spanish and Esperanto in syllables.
2. Close to Vietnamese and Mandarin in syllables; it may lose.
3. Much longer than Mandarin in written characters.
4. Worst in greetings, set phrases and words the 623 roots do not have.
