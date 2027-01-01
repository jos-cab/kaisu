# Dictionary guide

- **To read:** [Full dictionary](full-dictionary.md), with the 623 roots and the 414 fixed compounds.
- **To search and browse:** open `tools/translator/kaisu.html` in a browser. It searches by word or by Spanish meaning, filters by class and field, and jumps between related words. It works offline. Its interface is in Spanish.
- **From the terminal:** `python3 -m kaisu search water`, in Spanish, in English or in Kaisu.
- **For programs:** `dictionary/dictionary.json`, generated from `dictionary/roots.csv` and `dictionary/compounds.csv`.

## 1. What each entry says

| Field | Content |
| --- | --- |
| Word and pronunciation | How it is written and how it sounds |
| Gloss | Its English name, unique. It is only a label: **the definition decides** |
| Class | What role it plays in the sentence |
| Frame | Only for events and some qualities: what can go after it |
| Definition | The exact meaning, in English and in Spanish |
| Spanish | The Spanish words that match best |
| Example | A sentence checked by the analyzer |
| Near, opposite | Related words |
| Uses per million | Estimated frequency: it decided the length |

## 2. Classes

Each root has **one class**.

| Class | Roots | What it does |
| --- | --- | --- |
| Thing | 242 | Subject, object, or description of another thing |
| Event | 200 | What happens or is done. It can also be a thing: “swimming is good” |
| Quality | 85 | Describes a thing, says how the subject is, or how something is done |
| Link word | 27 | Place, time, cause, company… |
| Quantity or pointer | 17 | All, some, much, this, that… |
| Number | 16 | |
| Adverb | 12 | Already, still, always, only, maybe… |
| Circumstance | 9 | Here, now, where, when… |
| Interjection | 4 | Yes, hey, please, goodbye |
| Joining word | 3 | And, or, but |
| Mark | 3 | Question, presenting a name, closing |
| Builder | 2 | “Of” and “opposite” |
| Question word | 2 | What, who |
| Negation | 1 | No |

The 30 syllables of person and time are apart; they are in [Grammar](grammar.md), section 2.

## 3. Frames

The letters are explained in [Grammar](grammar.md), section 5. A root with several letters accepts several constructions: **col** has *tc*, so one knows **something** or knows **that** something happens.

An event without the letter *t* takes no object, except *i*, where the object means causing.

## 4. How the forms were chosen

All were assigned together, looking at the whole inventory:

1. The 340 most used roots receive one syllable; the rest, two.
2. No pair that is close in meaning differs only in a weak contrast.
3. Among what is allowed, frequent and close words were kept as hard to confuse as possible, according to published data on confusion of sounds.
4. Syllables that are offensive in widely spoken languages are avoided.

It is the best solution found, **not** a proven optimum. Sound and meaning are unrelated: two similar words are not relatives.

63 forms of one syllable are unused. Depending on the field of the new word, 35 to 63 of them keep the minimum distance; for an object, 57. Of two syllables, for an object, 9,186.

## 5. Adding or changing a word

The **Dictionary** database in Notion is the official version; this is a versioned copy. No change enters without an approved decision.

1. Check whether a root, rule, or compound already says it.
2. If not, apply the criterion in [Words, names, and numbers](words.md), section 1.
3. Ask for a free form: `python3 tools/free_forms.py --field object --near table,seat`.
4. Record the decision in Notion and, once approved, add the entry to the database.
5. Follow the procedure in [Notion and GitHub](sync.md) to bring it here.

An assigned form is **never changed or reused**. An automatic test guards this with the list `tests/forms-1.0.tsv`.

## 6. History

`dictionary/history.csv` keeps 1,431 entries: the 188 roots, 47 marks, and 8 labels of the previous version, and the 1,188 roots of the prototype, each with its current expression.
