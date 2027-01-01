# Human test plan

> **Pending. No test has been carried out.** The materials are ready and the answer columns are empty.

Materials: `human-tests/materials/`. Regenerate them with `python3 human-tests/build_materials.py`. Calculations: `python3 human-tests/score.py file.csv`.

## 1. Before starting

- **Written consent**, anonymous data, and the right to withdraw. Ethical review if minors or people with hearing loss take part.
- **A pilot** with 5 people corrects the instructions and gives the variation needed to calculate the final number of participants. Its data do not count.
- **The criteria do not change** after seeing results. They are guide values proposed by the design, not proven thresholds.
- **Voices:** at least two people record the texts after practising. No synthetic voice, because it would test something else.
- **Random order** of the items for each participant.
- **Two raters** who do not see the condition or each other's scores. Below 80% agreement, the instructions are clarified and the rating is repeated.
- **All** results are published, including bad ones.

## 2. Order

| Stage | Tests | Why |
| --- | --- | --- |
| A. Sounds | 1, 2, and 11 | If a sound fails, forms change: it is the most expensive change, so it goes first |
| B. Course | 6 | Six sessions of 60 minutes |
| C. Understanding | 3, 4, 5, and 12 | With those who finished the course |
| D. Producing | 7 and 10 | With the same people |
| E. Writing | 8 and 9 | A separate group or later, with two hours of practice |

Guide numbers: 20 people in A, from at least 5 language families; 30 in B to D; 20 in E, 5 of them with diagnosed dyslexia. In A, if possible, add 5 people who hear high sounds badly and give their results apart: the word boundary depends on hearing *s*. The pilot can change them.

## 3. The twelve tests

| # | What is tested | Material | Measure | Passes if | If it fails |
| --- | --- | --- | --- | --- | --- |
| 1 | Spontaneous pronunciation | `01`, 31 words that cover each sound twice | Sounds the raters hear as expected | Each sound ≥ 90% | 80 to 90%: the variant is accepted. Less: the sound is changed |
| 2 | Word recognition | `02a`, 60 delicate pairs and 60 controls; `02b`, 30 phrases said without pauses | Correct answers per pair; boundaries placed well | Delicate ≥ 95% in silence; boundaries ≥ 95% and, with a repeated consonant, at most 5 points less | One form of the pair changes; for boundaries, a pause or separating the consonants is studied |
| 3 | Sentence comprehension | `03`, 40 sentences | 0, 1, or 2 points per sentence | Mean ≥ 85% | The rule or word that fails most is reviewed |
| 4 | Comprehension with noise | `04`, 3 lists of 20 with equal mean length | Drop against the list without noise, and the same test in the person's own language | The drop is at most 10 points more than in the own language | The frequent words that are lost most get longer |
| 5 | Perceived ambiguity | `05`, 24 sentences with several possible structures | First meaning understood; others noticed; confidence | The first is the official one ≥ 85% | Comma or {{W: closer}} obligatory in that construction |
| 6 | Learning the grammar | `06a`, course of 93 words; `06b`, 20 good and 20 bad sentences | Correct answers at the end and after a week; hours used | ≥ 80% at the end and ≥ 70% after a week | The rule that fails most is simplified |
| 7 | Spontaneous production | `07`, 10 situations, in pairs | Success from 0 to 2 according to the partner; syllables per second; rules broken | Success ≥ 80% | The rules people do not use are reviewed |
| 8 | Reading | `08`, 30 plates in the script | Errors per syllable and time, against the same text in Latin letters | ≤ 2% errors; with dyslexia, no worse than in Latin letters | The confused signs are redesigned |
| 9 | Writing | `09`, dictation of 20 | What another person reads correctly; time | ≥ 95% of the syllables | The confused strokes are simplified |
| 10 | Word formation | `10a`, interpret 30 compounds; `10b`, name 20 concepts | Correct answers; whether another person understands the new word | ≥ 70% in `10a` and ≥ 80% in `10b` | A root is fixed or the compound changes |
| 11 | Proper names | `11`, 24 phrases, half with {{W: name_mark}} … {{W: closer}} | The name heard whole; whether the original is recognized | ≥ 95% presented; ≥ 80% not presented | The mark becomes always obligatory, or the adaptation changes |
| 12 | Causation and relatives | `12`, 32 sentences of eight types | Correct answers per type | Each type ≥ 85% | A causation mark becomes obligatory, or {{W: make}} |

## 4. Instructions for the participant

Read them as they are, in the participant's own language. The exact Spanish text is in `docs/es/pruebas-con-personas.md`.

1. “We are testing a language, not you. If something is not understood, the error belongs to the language.”
2. **1:** “Read each word aloud once, at your own pace. First you may look at the table of sounds for five minutes.”
3. **2:** “You will hear a word. Mark which of the two it is. In the second part, draw a line where you think each word ends.”
4. **3 and 4:** “You will hear the sentence twice. Write in your language what it means. If you are not sure, write the part you understood.”
5. **5:** “Read the sentence, with the dictionary at hand. Write the first thing you understood. Then, if another reading is possible, write it. Say from 1 to 5 how sure you are.”
6. **6:** “Say whether each sentence is well or badly formed. Whether it is true does not matter.”
7. **7:** “Say in the language what the card asks. Your partner will say in their language what they understood.”
8. **8 and 9:** “Read the plate aloud. Then write by hand what you hear. Another person will read it.”
9. **10:** “Say what you think each word means. Then create one for each concept.”
10. **11:** “Write the name of the person that you hear in each phrase.”
11. **12:** “Read or listen to the sentence and answer the question. ‘It does not say’ is a valid answer.”

## 5. Scoring

- **2 points:** who, what, and to whom agree. **1:** one part is missing or changed, but the fact is the same. **0:** another fact, or nothing.
- A difference of style costs nothing.
- Each result is given with its 95% interval. It passes if the value meets the criterion **and** the lower limit is at most 5 points below it.

## 6. When it can be called “validated”

Only for what was tested and with the people tested. For example: “comprehension validated with 30 adults from 5 language families”. The whole language will be validated when all twelve tests pass. **Today none has.**

## 7. What to do with failures

Each change needs a new decision, with the data. Then `python3 tests/run.py` and the failed test are repeated, with new people.
