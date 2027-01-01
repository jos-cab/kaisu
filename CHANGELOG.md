# Changelog

Versions follow `MAJOR.MINOR.PATCH`: major if a correct text stops being correct, minor for new words or rules, patch for corrections that change nothing in the language. Each linguistic change carries the number of its approved decision.

## 1.0.2 — 2027-01-01

No form and no rule changes.

- **Dictionary** (CLD-42): **hwen-junsi** is “dinner, supper”, in Spanish *cena*. The Spanish side also said *almuerzo*, “lunch”; it was a mistake, which the English side never had and no official text used.
- Translator: it no longer reads **hwen-junsi** back as *almuerzo*. *Almuerzo* becomes a description, **hwen ci je hwil coin**, “food that is at midday”. It is an ordinary phrase, not a new word of the dictionary.

## 1.0.1 — 2027-01-01

The language does not change: every correct text of 1.0.0 is still correct, and no word or rule was added.

### Open project

- **Public repository** (CLD-40). Content under CC BY 4.0, programs under MIT: [LICENSES](LICENSES.md).
- **Contributions** (CLD-41): [guide](docs/en/contributing.md), forms, and four states that keep a proposal apart from the official language.

### Website

- [jos-cab.github.io/kaisu](https://jos-cab.github.io/kaisu/): course in twelve lessons, dictionary, translator, writing, sounds, comparison and documents. [How it is made](docs/en/website.md).

### Voice

- Any word or phrase can be heard, following the official phonology. It is synthetic and no listener has assessed it: [what is measured and what is not](docs/en/voice.md).

### Translator

- Meaning is represented as data between the two languages, and every translation goes through one gate that checks dictionary, grammar and sounds: [inside the translator](docs/en/translator.md).
- About 190 Spanish synonyms for existing words, and many more patterns. On 250 sentences never seen before it translates 40 % and 82 % of those are right, in the judgement of the AI that made it.
- It no longer takes a common Spanish word for a name, and it declines set phrases.

## 1.0.0 — 2027-01-01

First official version.

### Language

- Phonology, grammar, 623 roots, 414 compounds, names and numbers, and the column script 2.0. In force: decisions CLD-7, CLD-15 and CLD-19 to CLD-39. [Summary](docs/en/decisions.md).
- **Official name: Kaisu** (CLD-38). Until now it was called “My language”.

### Repository

- Private official repository, primary sources and update procedure (CLD-39).
- Learner's manual in Spanish and English, with every example checked.
- Translator between Spanish and Kaisu, and dictionary, in one page.
- Comparison with six languages on 218 meanings, repeatable.
- Dictionary in CSV and JSON, rules in JSON.

### Corrections, with no change in the language

- Example of `cause`: *holsuk ken gjak.* is now *holsuk li ken gjak.* The old one lacked the obligatory syllable of person and time.

## Before 1.0

The earlier designs, from the first language with 185 roots to the prototypes of 1.0, are in the project archive in Notion. They are not in force and are not in this repository. `dictionary/history.csv` keeps the former form of each root.
