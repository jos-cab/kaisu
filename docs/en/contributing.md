# Contributing

Kaisu is free: anyone may use, copy, change and redistribute it without asking ([licences](https://github.com/jos-cab/kaisu/blob/main/LICENSES.md)). This page explains how to take part in the **official** version. Anyone who prefers something else may make their own variant.

## What you want to do

| I want to… | Where | What happens next |
| --- | --- | --- |
| Report an error | [Error form](https://github.com/jos-cab/kaisu/issues/new?template=1-error.yml) | If it does not change the language, it is fixed in the next patch version |
| Improve the site, the translator or the voice | [Improvement form](https://github.com/jos-cab/kaisu/issues/new?template=2-mejora.yml) | We discuss it and, if there is agreement, it is programmed |
| Propose a word | [Word form](https://github.com/jos-cab/kaisu/issues/new?template=3-palabra.yml) | It starts as a **proposal** |
| Propose a change of grammar, sounds or signs | [Grammar form](https://github.com/jos-cab/kaisu/issues/new?template=4-gramatica.yml) | It starts as a **proposal** |
| Run a test, above all with people | [Experiment form](https://github.com/jos-cab/kaisu/issues/new?template=5-experimento.yml) | It is published as an **experiment**, whatever the result |
| Ask or talk | [Discussions](https://github.com/jos-cab/kaisu/discussions) | |
| Send code or texts | [Pull request](https://github.com/jos-cab/kaisu/compare) | The tests run by themselves |

Write in Spanish or in English. The forms have both.

## The four states of a change in the language

Nothing moves from one state to another automatically.

| State | What it is | Where it is | Is it official Kaisu? |
| --- | --- | --- | --- |
| **Proposal** | An idea in writing, with its reason and examples | A GitHub issue with the label `propuesta` | No |
| **Experiment** | A proposal being measured, in a branch or in a study | Label `experimento`, with method and data | No |
| **Accepted change** | The author approved it and it has a **CLD** number | The Decisions database in Notion, state *Approved* | Not yet |
| **Incorporated** | It is in the dictionary or the grammar, with its tests, in a published version | `CHANGELOG.md`, [summary of decisions](decisions.md), state *Implemented* | **Yes** |

So a proposal with many supporters is still a proposal. The tools enforce it: the one that updates the dictionary refuses to work without a decision number.

## Proposing a word

Before proposing, check that it is needed:

1. **Look it up** in the [dictionary](full-dictionary.md), also by synonyms.
2. **Try a compound.** Any speaker may create one with the rules in [Words, names, and numbers](words.md): it needs no permission and no entry. Only compounds whose meaning is more specific than the sum of their parts are fixed in the dictionary.
3. **Try an explanation** of two or three words.

A new **root** is justified if the idea is frequent (the criterion in force is about 25 uses per million words, CLD-27) and the other ways are long or confusing.

The proposal must bring:

- the meaning, in a sentence that does not use the word itself, and what it does **not** mean;
- its class (thing, event, quality…) and, for an event, what may follow it: [Dictionary guide](dictionary.md);
- three sentences that need it, in Spanish or English;
- how it would be said today without it.

**There is no need to propose the form.** The program `tools/free_forms.py` assigns it among those that are free and not easily confused. A form already assigned never moves, and that of a retired word is not reused.

## Proposing a change of grammar

Say what cannot be said today, or what is misunderstood, with real examples. Then:

- write the new rule in one or two sentences;
- say which rule of [Grammar](grammar.md) changes and which correct texts would stop being correct;
- give at least five correct examples and two that must be rejected;
- look for the case that suits your rule worst, and include it.

## Review criteria

A proposal about the language is reviewed with these questions, in this order:

1. **Need.** Does it solve a problem that exists, with examples?
2. **Coherence.** Does it follow the rules in force, without creating an exception?
3. **Clarity.** Does every sentence still have one official reading? Can you still tell where each word ends?
4. **Distance.** If it brings a form, is it distinct from the others according to [Phonology](phonology.md)?
5. **Cost.** How much more is there to learn, and how many texts stop being correct?
6. **Evidence.** What shows it? Data from people weigh more than data from a program, and those more than an opinion.

**It is not a valid reason** that the language does better in the [comparison with other languages](https://github.com/jos-cab/kaisu/blob/main/benchmarks/REPORT.md). Saving syllables never justifies a change by itself.

The answer is written in the same issue, also when it is no. What is rejected is kept, with the reason.

## Running an experiment

What is needed most is **people**: learning a lesson, listening and repeating, reading the signs. There is a [plan](human-tests.md), and materials are ready in `human-tests/`.

- Write beforehand what you will measure and which result would change your mind.
- Publish everything, also what turns out badly for Kaisu.
- Do not publish names, voices or data of participants without their written permission.
- Say how many people took part and how they were chosen. Three friends are a useful test, not a validation.

## Sending code or texts

```
git clone https://github.com/jos-cab/kaisu
cd kaisu
python3 tests/run.py          every test
python3 site/build.py         builds the site in site/dist
python3 -m http.server -d site/dist 8000
```

You need Python 3.11 or later and Node 22 or later. Nothing else is compulsory.

- Always edit the source, never the generated file: the table is in [CONTRIBUTING.md](https://github.com/jos-cab/kaisu/blob/main/CONTRIBUTING.md).
- Examples are written as a **gloss** and the program puts the Kaisu text. That way no wrong example can enter.
- A small, explained change is reviewed sooner than a big one.

## Licence of what you contribute

You are not asked to hand over rights or to sign a contract. What you send stays under the same licence as the file you change: **CC BY 4.0** for texts, dictionary and other content, **MIT** for programs. You remain the owner of your part.

In pull requests we ask for one line, `Signed-off-by: Name <email>`, which `git commit -s` adds. It means that you accept the [certificate of origin](https://developercertificate.org/): that you wrote it or have the right to send it. It keeps other people's material from entering by mistake. You may use a pseudonym and GitHub's `noreply` address. Issues and proposals do not need it.

Do not send material from other projects without saying where it comes from and under which licence. What forbids commercial use or adaptations cannot be included.

## History of decisions

Every rule in force has a number, a reason and the alternatives that were discarded. The summary is in [Decisions](decisions.md). What came before version 1.0 is kept in the project archive and is not in force.

## Conduct

Criticise ideas, not people. Issues with insults, harassment or advertising are closed.
