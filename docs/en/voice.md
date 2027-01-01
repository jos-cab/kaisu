# The voice

The site says aloud any word or phrase of Kaisu. It does not use the Spanish voice of the system, which would read *j*, *g*, *h* or *c* by Spanish spelling. Every sound comes from the official [Phonology](phonology.md).

> **It is a synthetic voice, not that of a person who speaks Kaisu.** It shows how each letter sounds and where each word is divided. It is not a model of accent or intonation.

## From letters to sounds

`site/js/voice/phonetics.js` repeats the rules of `kaisu/phonology.py`, and an automatic test checks that both agree on the whole dictionary. For a text it gives:

1. words, with the parts of each compound separate;
2. syllables;
3. sounds, in the international phonetic alphabet;
4. stress on the first syllable, which the norm advises;
5. pauses, according to the punctuation. The melody does not change in questions: in Kaisu it never means anything.

## Two voices

| | Recorded in pieces | Formant synthesiser |
| --- | --- | --- |
| Use | The normal one | Reserve, and can be chosen |
| What it is | 1,429 short takes of the 447 syllables, the inner parts with *s* and the words of two syllables. They were made with a free neural voice that was given **sounds**, not letters | A program that computes the wave from the frequencies of each sound |
| Sounds | Fairly natural | Artificial |
| Size | 4.5 MB in all; only what is needed is downloaded | 12 KB |
| Offline | What has been heard, or everything if it is downloaded from [Sonidos](https://jos-cab.github.io/kaisu/pronunciacion/#sin-conexion) | Always |

Neither needs a server, a key or a payment, and no text leaves the device.

## How faithful it is

It was measured with an automatic recogniser of sounds that does not know Kaisu. For each take we looked at the place of the right unit among all the possible ones: 447 syllables, or the words of its kind.

| Right unit | In first place | Among the first 3 | Among the first 10 |
| --- | ---: | ---: | ---: |
| Recorded voice, inside a phrase | 89 % | 97 % | 99.7 % |
| Recorded voice, alone or at the end | 63 % | 92 % | 99 % |
| Formants, inside a phrase | 37 to 39 % | 61 to 66 % | 79 to 83 % |
| Formants, at the end | 30 % | 49 % | 69 % |

Read it with care:

- The best of several takes of each unit was kept, according to that same recogniser, so the figures are **optimistic**.
- The recogniser fails more at the end of a phrase and with diphthongs, also with human voices.
- **Nobody has checked with listeners** whether it is understood.

## Sounds that are not quite right

| Sound | What happens |
| --- | --- |
| *g* at the beginning | Sometimes weak, near *d* or *b*. It is the weakest consonant of the voice |
| *ain, aun, oin* | The final *n* may be covered by the diphthong |
| *h* | It sounds like a soft Spanish *j*, which the norm accepts. It is not the breath of English *h* |
| Final *k* | Short |
| Two equal consonants in a row | Both are said, with a minimal pause between them. A person would lengthen them |
| Phrases | They are joined words. The rhythm is more even than a person's |
| Long names | They are put together from single syllables, and the player says so |

The list of doubtful takes is in `site/audio/check.json`.

## Changing the voice

A voice is an object with a name and a function `render`, which receives words with their sounds and returns a wave. It is added with `register()` in `site/js/voice/voice.js`. The interface does not change. What would improve the site most is **a person who records the 447 syllables**: the script is the list in `site/audio/index.json`, and `tools/voice/pack.py` builds the files.

## Making it again

`tools/voice/` has the programs that generated the takes. The model and its data are not in the repository: the voice is [davefx](https://huggingface.co/rhasspy/piper-voices/tree/main/es/es_ES/davefx/medium), from Piper, trained with public-domain recordings.
