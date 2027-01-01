# Phonology 1.0

Decisions: CLD-7, CLD-19, CLD-20, CLD-21, and CLD-33. Program: `kaisu/phonology.py`.

## 1. Sounds

| Letter | Sound | Note |
| --- | --- | --- |
| p t k | /p t k/ | Aspiration is allowed |
| b d g | /b d g/ | Voiced. *g* always as in “go” |
| m n | /m n/ | |
| l | /l/ | A light r is also accepted |
| j w | /j w/ | *j* as the y of “yes”; *w* as in “we” |
| h | /h/ | The rough h of Spanish “jota” is also accepted |
| c | /t͡ʃ/ | As ch in “church” |
| s | /s/ | **Only inside a word**, never at its start |
| i e a o u | /i e a o u/ | As in Spanish or Italian |
| ai au oi | /ai̯ au̯ oi̯/ | One syllable each |

The accepted variants never change the meaning. There is no tone, and melody never changes what is said. Stressing the first syllable of each word is advised, but stress does not tell words apart either.

## 2. Syllable

**Consonant + (j or w) + vowel + (n, l, or k).**

- The consonant is obligatory.
- *j* can follow **p b g m h**, and only before *a, o, u, au*: {{W: girl}} “girl”, {{W: here}} “here”.
- *w* can follow **t d g h**, and only before *a, e, i, ai*: {{W: father}} “father”, {{W: above}} “above”.
- After *ai, au, oi* only *n* can close: {{W: three}} “three”.
- *ji* and *wu* do not exist.

This gives **447 syllables** that can begin a word.

## 3. Word

A word is **one syllable**, or one syllable followed by one or two inner parts that begin with **s**: {{W: water}} “water”, {{W: animal}} “animal”. No root has more than two syllables today.

It can end in a vowel, a diphthong, *n*, *l*, or *k*. No special ending is needed.

## 4. Where each word ends

> **A word begins at every syllable that does not begin with s.**

A consonant between two vowels always belongs to the second one. With these two rules, any string divides in only one way, without pauses:

`miwalman` → {{T: MI want water .}}

The program checks all the 447 × 447 pairs of syllables and 24,000 strings of dictionary words: none has another division.

**Two equal consonants.** When a word ends with the consonant that begins the next one, **both** are said, or one long one: for example, the two *l* of {{W: girl LI}}. This is the delicate point of the design. If only one were said, 2.8% of the boundaries measured would give another word. Only a test with people can say if it matters.

## 5. Distance between forms

- Weak contrasts: **p/t/k, b/d/g, m/n, i/e, o/u**. Noise confuses them most.
- No two roots of one syllable differ **only** in weak contrasts if they belong to the same field, if the dictionary marks them as near or opposite, or if both are grammatical words. Between roots of two syllables it never happens.
- */s/* is never the only difference between two words.
- Between distant fields, 190 delicate pairs remain on purpose: context separates them.

## 6. Length

Length depends on frequency: the 340 most used roots have one syllable; the other 283 have two. The 30 syllables of person and time also have one.

A form that has been assigned **does not move**, even if the use of the word changes.
