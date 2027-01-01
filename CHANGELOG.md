# Changelog

Versions follow `MAJOR.MINOR.PATCH`: major if a correct text stops being correct, minor for new words or rules, patch for corrections that change nothing in the language. Each linguistic change carries the number of its approved decision.

## 1.0.4 — 2027-01-01

No form, no rule, and no sound changes. The meaning left pending in 1.0.3 is now decided.

- **pjan-bjan** (CLD-47) is *transmitir, emitir un mensaje hablado*, “broadcast; transmit speech”: to transmit a voice or a spoken message through a machine or a technical system. It is not sending data in general. It no longer says *llamar por teléfono*, which is **hjok**.
- This is a **new decision** of the author, made from the parts of the word and to avoid two words for the same thing. It is not a meaning confirmed by the history, and the history says so.
- **Compounds can have a definition.** `dictionary/compounds.csv` has two new columns, `definition_en` and `definition_es`, and `dictionary.json` a `definition`. They are empty where no decision fixed the scope: today only **pjan-bjan** has one.
- `dictionary/meaning-history.csv` keeps the pending row of 1.0.3 and adds the decision, with the new result `decided`.
- Translator: *transmitir* is accepted with a voice, a message, words, a talk or news, and declined with anything else, such as data, music or electricity. It used to translate them all.

## 1.0.3 — 2027-01-01

No form, no rule, and no sound changes. Six doubtful compounds were judged one by one, by their parts, their written intention, and their official uses (CLD-43). A difference between Spanish and English was not enough to change any.

- **Corrected.** **nal-gjal** is *cruel*, not *tacaño*, “stingy” (CLD-44). **jain-lai** is *hacer bien*, not *lograr*, “achieve” (CLD-45). **mjak-mjau** is *hecho*, not *verdad*, “truth” (CLD-46). Their English equivalents do not change.
- **Kept.** **poisan-nelsil**, *manta, sábana*, and **pju-nain**, *factura, recibo*.
- **Pending.** **pjan-bjan**, *llamar por teléfono, transmitir* and “broadcast”: the evidence does not decide (CLD-47). The entry stays as it was, and the dictionary and the translator say so.
- **New file** `dictionary/meaning-history.csv`: what each reviewed meaning said before, what it says now, and why. It includes the correction of 1.0.2.
- **Pronunciation of compounds.** `dictionary.json` and the site joined the parts, /hwenjun.si/. They now keep them apart, /hwen jun.si/, as the manual, the translator, and the official program already did. How compounds are said does not change.
- Translator: *lograr* is now **jel**, whose definition says it, and *lograr* or *conseguir* with a verb is declined: it used to say “do well”. *Realidad* goes with *verdad*. *Tacaño* is declined. *Llamar por teléfono* is **hjok**, whose definition says it, and not the pending compound.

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
