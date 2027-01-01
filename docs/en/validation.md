# Validation

> **No person has tested the language.** The results on this page come from programs.

## 1. Four levels of evidence

| Level | What it means | What exists today |
| --- | --- | --- |
| **Verified automatically** | A program checked an exact rule | Phonology, boundaries, dictionary, grammar of the examples, names, numbers, and writing |
| **Evaluated with AI models** | A model translated or judged. It says nothing certain about people | The corpus was translated, and the definitions written, by the AI that designed the language. Comprehension was evaluated only for prototype v3 |
| **Reviewed by the designer** | Someone in the project read and approved it | The author authorized the decisions. There is no record of an entry-by-entry review |
| **Pending human participants** | Only a person can answer | Everything in [Human test plan](human-tests.md) |

## 2. Automatic tests

`python3 tests/run.py` runs the 105 tests. GitHub repeats them with every change.

| File | What it checks |
| --- | --- |
| `test_phonology.py` | Inventory, 447 syllables, sequences, 199,809 pairs of syllables, and long strings with only one division |
| `test_dictionary.py` | Complete fields, valid forms without collisions, distance, classes, frames, examples, relations, compounds, and history |
| `test_grammar.py` | Person, time, negation, questions, order, attachment, relatives, causation, what must be rejected, and the whole corpus |
| `test_names_numbers.py` | 112 names, 20,000 random ones, closing, and numbers both ways |
| `test_script.py` | Different signs, conversion both ways, reading from the image, eight orientations, font |
| `test_integration.py` | From the gloss to the signs and back; coherence among dictionary, grammar, and corpus |
| `test_docs.py` | Each example of this documentation and of the manual, and that it is up to date |
| `test_rules.py` | The rules in a format for programs, and their examples |
| `test_translator.py` | The translator: its analyzer agrees with the official one, what it gives is always grammatical, the meaning layer loses nothing, and no engine can invent words |
| `test_voice.py` | The sounds of the website are those of the official phonology, and there is a recorded take for every syllable and word |
| `test_site.py` | The website: links, valid examples, signs equal to the official ones, complete dictionary, nothing private |
| `test_benchmarks.py` | The frozen inputs of the comparison have not changed, and its results repeat |

`node tests/browser.mjs` tests the website in a browser: search, translation, sound, exercises, keyboard, no connection, and the accessibility that a program can check. It runs in Chromium before every deployment, and separately in the engines of Firefox and Safari.

## 3. Efficiency

### The main comparison

218 messages in fourteen categories, seven languages, with published human translations in six of them. The protocol was written before translating. Kaisu's total against each language; negative is shorter. In brackets, the 95% interval.

| Against | Syllables | Sounds | Characters |
| --- | --- | --- | --- |
| English | **−13.4%** [−16.4, −10.2] | −2.1% [−5.4, +1.3], no clear difference | −13.6% |
| Spanish | −39.1% | −24.1% | −19.9% |
| Mandarin Chinese | −20.2% | −12.0% | **+161.6%**, much longer |
| Turkish | −37.6% | −22.2% | −12.6% |
| Vietnamese | −10.1% | −7.4% | −16.7% |
| Esperanto | −36.8% | −22.1% | −15.4% |

Results by category, method, and limits: [report](../../benchmarks/REPORT.md).

### The earlier measurements

They were made while designing version 1.0, with other sentences, longer and more formal. Some come from talks whose licence does not allow publishing them here, so these figures **cannot be repeated from this repository alone**. Syllables against other languages.

| Comparison | Blind, 91 sentences | Regression, 390 sentences |
| --- | --- | --- |
| English, all | **−20.9%** [−24.6, −16.6] | −20.5% [−22.7, −18.3] |
| English, everyday | −13.2% [−18.1, −7.9] | −15.8% [−18.0, −13.6] |
| English, formal | −25.8% [−31.2, −20.1] | −23.8% [−27.2, −20.3] |
| Spanish | −42.7% | −44.5% |
| Esperanto | −40.9% | −40.3% |
| Sounds, against English | −11.0% | −11.0% |

- The blind sample was drawn **after** freezing the language. Its first translation, without any correction, gives −20.7%; the figure in the table includes the later corrections, explained in the project record.
- The regression corpus was used to design: its figure is **not** an independent test.
- If each name carried the mark **nisu**, the blind saving would be −13.5%.

| | Previous language (CLD-18) | Prototype v3 | Version 1.0 |
| --- | --- | --- | --- |
| Syllables in 24 shared sentences | 557 | 142 | 144 |
| Against English, blind sample of each version | not measured | −20.5% | −20.9% |
| Everyday, blind sample of each version | not measured | −17.7% | −13.2% |
| Roots | 185 | 1,188, undefined | 623, defined |
| Sentences with one possible structure | all | none | 72% of the units; with the joining rule, all |

The blind samples of the prototype and of 1.0 are different, so compare those figures with care. In everyday sentences 1.0 saves less than what was measured in the prototype.

## 4. Clarity

- **Possible structures without the joining rule**, blind: median 1, mean 2.26, maximum 50. With the rule, always one.
- **Leaving out li** did not raise the structures in any of the 25 units measured.
- **Noise, simulated with an ideal listener:**

| Words recovered, blind | No noise | Noise 0.1 | Noise 0.2 |
| --- | --- | --- | --- |
| This language | 99.7% | 94.3% | 89.3% |
| This language, without hearing *s* | 99.3% | 93.9% | 88.0% |
| English | 99.6% | 96.1% | 91.4% |

With noise, the language does **slightly worse than English**. It is the price of short words.

## 5. Limits

1. The same AI that designed the language translated into it, knowing the goal. This holds for both measurements. In the prototype, two independent translators saved less: −13.7% and −12.4%. This has not been repeated with 1.0.
2. Fewer syllables are not the same as less time: real speed is unknown.
3. Two equal consonants at a boundary could merge: 2.8% of the boundaries, in 18 of 91 sentences.
4. The frequencies come from English.
5. An AI wrote and reviewed the Spanish glosses.
6. A program says whether a sentence follows the rules, not whether it is understood.
7. There are few sentences of each kind: the figures by category are indicative.
8. The analyzer is more tolerant than the rule at one point: it accepts **hjan** together with “where” or “what”, where the rule asks to leave it out. It cannot tell this from an indirect question.
