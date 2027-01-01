# New words, names, and numbers

Decisions: CLD-27, CLD-28, CLD-32, CLD-34, and CLD-35. Programs: `kaisu/names.py`, `kaisu/numbers.py`, and `dictionary/compounds.csv`.

## 1. Compounds

**First what the thing is; then what tells it apart.** It is the same order as in the phrase, so there is no new rule.

| Compound | Parts | Meaning |
| --- | --- | --- |
| **lol-lil** | clothes + foot | shoe |
| **cau-cin** | person + heal | doctor |
| **twe-wolsul** | room + cook | kitchen |
| **nal-hel** | opposite + happy | sad |

- They are written with a hyphen and said together, with no joining sound.
- An **event** can describe a thing directly only inside a compound: **cau-gwe** “writer”. Outside it, **ci** is needed: **cau ci gwe.** “the person who writes”.
- A compound behaves as its first part: **lol-lil** is a thing; **gwal-col** “investigate” is an event.
- Regular series:
  - **person-** who does something as a role; **thing-** object for something; **place-** place for something; **science-** study of something.
  - **property-** the quality as a thing: **waun-kun** “temperature”.
  - **opp-** the opposite. It does not change the class.
  - **part-** a part: **twak-gok** “organ”.
- Any speaker can make a new compound. The dictionary **fixes** 414 because their meaning is narrower than the sum of their parts.

### When to create a root

A new root costs memory and a short form. Create one only if all three hold:

1. No root, rule, or compound says it clearly.
2. The concept is used at least **25 times per million words**, or it is basic and its compound would be confusing.
3. Its definition does not depend on another root that could be used instead.

With these rules, 623 of the 1,188 roots of the prototype remained. The others are said with rules, compounds, or phrases, and all have their equivalent in `dictionary/history.csv`. Four basic roots are a little under 25: sheep, mouse, grass, and lie down.

## 2. Proper names

Names are adapted from their **pronunciation**, not from their spelling.

1. **One syllable for each vowel.** A vowel is never added.
2. Each sound goes to the nearest one of the language: f→p, v→b, r→l, z→s, sh and ch→c, ñ→n.
3. If a vowel has no consonant before it, it takes *h* at the start; *j* after *i, e*; *w* after *o, u*.
4. At the start, *s* becomes *c*.
5. A group of consonants keeps what fits in the syllable; the rest is lost.
6. Only *n, l, k* remain at the end of a syllable.
7. If the result would contain the word *wise*, its *s* becomes *c*.

| Name | Pronunciation | In the language |
| --- | --- | --- |
| Ana | ana | **Hana** |
| Carmen | kaɾmen | **Kalmen** |
| María | maɾia | **Malija** |
| Sofía | sofia | **Copija** |
| William | wɪljəm | **Wiljen** |
| Yuki | jɯki | **Juki** |

They are written with a capital letter. The adaptation is the default form; if it sounds bad in the language of its owner, as *Pedo* for Pedro does in Spanish, the owner can choose another valid form. 112 test names give 109 different forms; Louis and Li, John and Zhang, and Minh and Ming coincide.

**Presenting a name in speech.** The first time an unknown name is said, it goes between **nisu** and **wise**: **cil mo li nisu Hana wise.** “my name is Ana”. This shows where it begins and ends, even if its form matches words of the language. Later the name alone is enough. Writing does not need it: the name sign shows it.

A name can also keep its original spelling, between ‹ ›. Then it has no pronunciation in the language.

## 3. Numbers

| Number | How to say it |
| --- | --- |
| 0 to 4 | **bak**, **pja**, **loin**, **kaun**, **pal** |
| 5 to 9 | **dul**, **bin**, **bai**, **bau**, **ban** |
| 10, 100, 1,000, 1,000,000 | **bik**, **kain**, **mel**, **wausoi** |

- **Digit + power, from large to small.** 23: **loin bik kaun**. 1906: **mel ban kain bin**.
- “One” is not said before a power: 10 is **bik**.
- The number goes after the thing: **coin kaun.** “three days”.
- **Order:** **bol** + number: **coin bol kaun.** “third day”. “First” is **hin**.
- **Decimals:** **bjal** and the digits one by one: 3.14 is **kaun bjal pja pal**.
- **Codes and telephones:** the digits one by one.
- **Percent:** **twak-kain**: **cau twak-kain loin bik.** “20% of the people”.
- **Times:** **ma wok lo je wa kaun.** “I saw him three times”.

The base is ten.
