# Inside the translator

It translates between Spanish and Kaisu in the browser, with no server and without sending anything. This page explains how it works, how often it is right and how it can grow.

## State

| | |
| --- | --- |
| Engine in use | Deterministic rules. The same input always gives the same output |
| Kaisu → Spanish | Any sentence that the official grammar accepts |
| Spanish → Kaisu | Simple sentences and some complex ones. What it does not understand **it does not translate**, and it says why |
| Needs a connection | No, after the first visit |
| Cost per query | Zero |

### How often it is right

Measured on 250 sentences of [Tatoeba](https://tatoeba.org), of three to eight words, drawn at random and never seen while the rules were written. It was run once.

| Result | Sentences | Right, in the judgement of the AI that programmed it |
| --- | ---: | ---: |
| Not translated | 149 | |
| **Checked** translation | 77 | 64 (83 %) |
| **Unchecked** translation | 24 | 19 (79 %) |
| **Translated in all** | **101 (40 %)** | **83 (82 %)** |

“Checked” means that the grammar accepts it and that, read back, it says the same. **It does not mean that a person has reviewed it**, and so one in six still fails: above all for words with two senses and for set phrases. The sample with the judgements is in `tools/translator/unseen-sample-1.0.1.tsv`.

## How it works

```
Spanish text
   │  engine: proposes one or several readings
   ▼
meaning (data)  ◄──►  official gloss
   │  gate: official dictionary, grammar and sounds
   ▼
Kaisu text  ──►  reading back  ──►  state and warnings
```

### 1. The engine proposes

The rule engine analyses the sentence, looks up every word in the dictionary and tries the patterns it knows. It gives up to four readings, in order.

### 2. Meaning is data

`semantics.js` represents what the sentence says without depending on either language: who takes part, what happens, when, what is denied, how much, how the clauses are related. For example, {{T: MA no see LO .}} is:

```
{type: "sentence", end: ".", units: [{type: "clause", mood: "statement",
  subject: {type: "person", person: "first"}, time: "past",
  predicate: {type: "event", negated: true, event: "see",
              object: {type: "person", person: "third"}}}]}
```

That form becomes a gloss, and the gloss becomes that form. In the 1,467 official texts the meaning is kept there and back.

### 3. The gate decides

`engine.js` is the only part that writes Kaisu. It checks that:

- every word is in the official dictionary;
- the official grammar accepts the sentence;
- everything can be pronounced;
- read back, it says the same.

An engine **cannot** add a word or a rule: what does not pass the gate is not shown as a translation. An automatic test uses a fake engine that invents words, and the gate refuses it.

### 4. The page does not know the engine

The interface asks for a translation and always receives the same format: result, meaning, word-by-word analysis, rules used, warnings and one of three states.

| State | Means |
| --- | --- |
| Checked | It passes the gate and the reading back agrees |
| Unchecked | It passes the gate, but the reading back differs, or a model proposed it |
| Not translated | No proposal passes, with the reason |

## Adding an engine

```
KaisuTranslator.register({
  id: 'my-engine', name: 'My engine', kind: 'model', needs: 'download',
  toKaisu: async text => [{source: text, candidates: [{gloss: 'MI want water .', confidence: .8}]}]
});
```

An engine with `kind: 'model'` never gets the state “checked”, even if the reading back agrees. It may give a gloss or a meaning. The model would receive the dictionary and the rules as input (`dictionary/dictionary.json`, `rules/rules.json`), and its output is a proposal.

## Which engine is worth it

Approximate figures for short sentences, estimated on 1 January 2027. They are orders of magnitude, not quotations: check prices before deciding.

| | Rules (in use) | Model in the browser | Commercial API | Hybrid |
| --- | --- | --- | --- | --- |
| Infrastructure | None | None; a download of 0.3 to 2 GB per person | A server of our own that keeps the key and limits use | That of each part |
| Cost per query | 0 | 0 for the project; battery and memory of the user | A fraction of a cent to a few cents, depending on the model and how much grammar is sent | Only what the rules do not solve |
| Waiting | Milliseconds | Seconds, and far longer the first time | One to several seconds | Milliseconds for what is solved |
| Privacy | The text never leaves the device | The same | The text goes to a third party | Depends on the part |
| Coverage | Low: 4 in 10 short sentences | Unknown: no model has seen Kaisu | Probably high, not measured | Probably high |
| Risk | It keeps silent more than it could | Inventing words | Inventing words, losing the service, a bill | The same, behind the gate |
| Maintenance | Lexicon and patterns | Choosing and updating the model | Keys, abuse, price changes | The greatest |
| Grows with visits | Yes, free | Yes, free | Cost grows with use | Grows less |

**Now:** rules. They are free, private, explain every step and do not lie when they do not know.

**Later, if there is demand:** hybrid. Rules first and a model only for what they do not solve, with the gate in between and the state “unchecked”. The reasonable first step is an optional local model that the person decides to download. A commercial API needs a server, a spending limit and the author's authorisation: **none is contracted or planned**.

Before any model is switched on it must be measured with a new sample of sentences, and the result published beside that of the rules.

## Improving it

- A missing synonym: one line in `tools/translator/src/lexicon-es.txt`, always towards an official word.
- A missing pattern: `tools/translator/src/to-kaisu.js`.
- Then `python3 tools/translator/build.py` and `python3 tests/run.py`.
