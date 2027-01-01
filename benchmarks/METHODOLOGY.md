# Methodology

The protocol was fixed in [PREREGISTRATION.md](PREREGISTRATION.md) before any sentence was translated into Kaisu. `FROZEN.txt` holds the hashes of what was frozen: dictionary, grammar, candidates, exclusions and protocol. This benchmark is about communication between people. It says nothing about language models or tokens.

## 1. Corpus

- **218 independent meanings in 14 categories:** greetings, introductions, basic needs, everyday actions, descriptions, locations, relationships, questions, negations, instructions, time, cause, compound sentences, complex text. Sixteen each, except introductions and cause, with 13, because no more candidates survived the review.
- **Sources.** 202 sentences of [Tatoeba](https://tatoeba.org) that exist in all six languages, and 16 passages of [FLORES-200](https://github.com/facebookresearch/flores), translated by professionals, for the complex category.
- **Selection.** A fixed pattern on the English text found the candidates; they were shuffled with a fixed seed. Nobody chose sentences. Those used earlier to design or test the language were left out.
- **Exclusions.** Repeated meanings, idioms that differ between languages, and translations that say something else. Each one is listed in `corpus/review.tsv`. They were decided before any Kaisu version existed.

## 2. Languages

Kaisu, English, Spanish, Mandarin Chinese, Turkish (agglutinative: much grammar inside each word), Vietnamese (isolating and very dense per syllable) and Esperanto (the planned language with most speakers). Each keeps its own orthography.

## 3. Translations

- The six comparison languages use the **published human translations as they are**, including imperfect ones.
- **Kaisu was translated by the AI that designed the language**, knowing the purpose of the test. This is the main weakness of the benchmark.
- Every Kaisu sentence is accepted by the official grammar. No word, rule or form was added or changed.
- The first version is kept in `corpus/kaisu-first-version.tsv`: 1,795 syllables. The corrected version has 1,819. Corrections were made only for errors of meaning or grammar, and they made the text longer.
- All 218 meanings could be expressed. 37 notes record what was paraphrased, built as a compound or lost.

## 4. Metrics

There is no overall score, because adding letters, sounds and learning cost would need arbitrary weights.

**A. Written length.** Characters with and without spaces, and words, in each language's normal orthography. Kaisu writes numbers as words even where others use digits. The column script is reported apart.

**B. Spoken length.** Syllables and phonemes of what is read aloud, numbers included.

| Language | How it is counted |
| --- | --- |
| English | CMU Pronouncing Dictionary (American). When a word has variants, the one with **fewer syllables**. Diphthongs count as one phoneme. Both choices favour English |
| Spanish | From spelling, with the rules of syllables and diphthongs. Diphthongs count as two phonemes |
| Mandarin | One syllable per character; initial and final of pinyin. Tone is not counted |
| Turkish, Esperanto | One phoneme per letter, one syllable per vowel. Turkish *ğ* is not counted |
| Vietnamese | One syllable per written syllable. Tone is not counted |
| Kaisu | One phoneme per letter, so diphthongs count as two |

**C. Communicative efficiency.** Meaning per syllable, phoneme and character relative to English, on the same 218 meanings. Share of grammatical words, from Universal Dependencies tags (for Kaisu, from the class of each root). Agreement marks: words whose form repeats information that another word already gives. Distinctions left to context.

**D. Structural complexity.** Irregular verb forms found in the corpus (English and Spanish), structural ambiguity of Kaisu **without** its joining rule, and typological features from [WALS](https://wals.info). Kaisu's own column in that table is our description, not WALS data.

**E. Learning load.** Different words and written signs needed for the whole corpus, and how many words cover 80 % of it. These are indirect. **Nobody has learned Kaisu**, so real learning cost is unknown.

## 5. Statistics

Differences are ratios of totals: Kaisu divided by the other language, minus one. Negative means Kaisu is shorter. The 95 % intervals come from resampling the meanings 10,000 times (bootstrap, seed 1). When an interval includes zero, the report says there is no clear difference. Figures by category rest on 13 to 16 meanings and are indicative; they carry no interval.

Groups: **short** (173 meanings), **joined** (29: cause and compound) and **complex** (16).
