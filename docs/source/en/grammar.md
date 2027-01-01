# Grammar 1.0

Decisions: CLD-22 to CLD-26, CLD-30, CLD-31, CLD-32, and CLD-36. Program: `kaisu/grammar.py`.

The analyzer checks every sentence on this page. Crossed-out examples are errors.

## 1. The sentence

**Subject, event, object.** Always in that order.

- {{G: MI see dog .}}, I see a dog.
- {{G: dog see MO .}}, the dog sees me.
- {{X: MI dog eat .}} and {{X: eat dog MI .}} do not exist.

What something is, how it is, or where it is goes in the place of the event, without a verb “to be”:

- {{G: MI person-heal .}}, I am a doctor.
- {{G: house this LI old .}}, this house is old.
- {{G: LA at city .}}, he was in the city.

To say that something exists: {{G: problem LI exist .}}, there is a problem.

## 2. Person and time

One syllable joins both. The consonant gives the person and the vowel gives the time.

| | -i present or general | -a past | -u future | -e conditional | -o not subject, or wish |
| --- | --- | --- | --- | --- | --- |
| **m-** I | {{W: MI}} | {{W: MA}} | {{W: MU}} | {{W: ME}} | {{W: MO}} |
| **t-** you | {{W: TI}} | {{W: TA}} | {{W: TU}} | {{W: TE}} | {{W: TO}} |
| **l-** he, she, it, they | {{W: LI}} | {{W: LA}} | {{W: LU}} | {{W: LE}} | {{W: LO}} |
| **d-** we | {{W: DI}} | {{W: DA}} | {{W: DU}} | {{W: DE}} | {{W: DO}} |
| **g-** they; people in general | {{W: GI}} | {{W: GA}} | {{W: GU}} | {{W: GE}} | {{W: GO}} |
| **c-** that, who (relative) | {{W: CI}} | {{W: CA}} | {{W: CU}} | {{W: CE}} | {{W: CO}} |

- The forms in **-i, -a, -u, -e** are only subjects. They go right before what is said of the subject.
- The form in **-o** is everything else: object, after a link word, owner. {{G: LA give MO book TO .}}, he gave me your book.
- **Noun subject:** noun + **l-** + event. {{G: mother MO LA come .}}, my mother came.
- The **conditional** says what would happen: {{G: if TE ask , ME help TO .}}, if you asked, I would help you.
- **g-** avoids saying who: {{G: GA steal car MO .}}, my car was stolen. It is the “passive” of the language.
- Number is not obligatory. When it matters: {{W: person pl}} “people”, {{W: TO all}} “all of you”.

Time is marked on each predicate and is counted from the moment of speaking. In the content of saying, thinking, knowing, and similar, it is counted **from the main event**: {{G: LA say LI want water .}}, he said he wanted water; {{G: LA say LA eat .}}, he said he had eaten.

### Leaving out li

In the present, **li** is left out when three conditions hold:

1. The subject is a thing or a name with simple descriptions, without {{W: of}} “of”, a link phrase, or a relative, and is not an event.
2. An event follows, alone or with an adverb before it.
3. There is no negation.

- {{G: dog eat .}}, the dog eats. {{G: dog big always eat .}}, the big dog always eats.
- With li: {{G: dog LI big .}} (quality), {{G: dog CI run LI eat .}} (relative), {{G: dog LI no eat .}} (negation).
- {{G: dog no eat .}} means something else: no dog eats.

**La, lu, le** are never left out, because they carry the time. Leaving out li adds no possible structure in the cases measured.

## 3. Negation

{{W: no}} goes **before** what it denies, and **after** a thing to say “no, none”.

- {{G: MI no know .}}, I do not know.
- {{G: MI want no go .}}, I want not to go. {{G: MI no want go .}}, I do not want to go.
- {{G: MI see person no .}}, I see nobody. One negation is enough.
- {{G: no touch LO !}}, do not touch it!
- To correct or add, it can go before a thing: {{G: MI want tea , no coffee .}}, I want tea, not coffee.

{{W: opp}}, joined with a hyphen, makes the opposite of a word: {{W: opp-long}} “short”. It does not deny: “not long” can be medium.

## 4. Things and what describes them

**Everything goes behind the thing:** quality, number, quantity, owner, another thing.

- {{G: house big three MO .}}, my three big houses.
- {{G: book all this .}}, all these books.
- {{X: this man this house LI old .}} A pointer before the thing does not exist.

| What describes | How to say it |
| --- | --- |
| Quality | {{T: water cold .}} cold water |
| Owner, a pronoun | {{T: house MO .}} my house |
| Owner or relation, a name or a simple thing | {{T: house =Ana .}} Ana's house |
| Owner with its own descriptions | {{T: house of friend MO .}} my friend's house |
| Quantity | {{T: water much .}} much water |
| Order | {{T: day nth three .}} the third day |
| An event or a phrase | with a relative: {{T: person CI run .}} the person who runs |

An event never describes a thing directly: it needs **ci** or **co**.

There is no article. To be precise: {{W: this}} “this”, {{W: that}} “that”, {{W: some}} “some”.

## 5. Events

Each event accepts certain parts after it. The dictionary gives them as letters:

| Frame | What can follow | Example |
| --- | --- | --- |
| i | nothing; with an object, the subject **makes** the object do it | {{T: child sleep .}} the child sleeps · {{T: MI sleep child .}} I put the child to sleep |
| t | an object | {{T: MI eat bread .}} |
| d | who receives, and the object | {{T: MI give LO book .}} |
| c | a complete sentence | {{T: MI know TI good .}} |
| v | another event of the same subject | {{T: MI want eat .}} |
| w | a sentence that is the effect | {{T: MI make LO laugh .}} |
| b | a quality, thing, or event that completes it | {{T: LA become old .}} |
| m | the place one goes to, or what for | {{T: MI go city .}} · {{T: MI go eat .}} |

**Causing has no mark.** An event with frame *i* and an object, or a quality with an object, says that the subject causes it:

- {{G: paper burn .}}, the paper burns. {{G: MA burn paper .}}, I burned the paper.
- {{G: MI clean hand .}}, I clean my hands: I make them clean.
- {{G: news happy MO .}}, the news makes me happy.

To make someone do something, use {{V: make}}, {{V: allow}}, {{V: order}}, {{V: request}}, or {{V: help}} with a sentence: {{G: MA make LO wait .}}, I made him wait. In that sentence, the effect, the subject takes **-o** and there is no time. {{V: want}} works the same way: {{G: MI want LO go .}}, I want him to go. What one knows or says is a normal sentence: {{G: MI know LI go .}}, I know that he goes.

**Who receives** goes before the object if it is a pronoun or a name; otherwise with {{V: to}}: {{G: MA give book to friend MO .}}

**Manner and degree.** A quality right after the event says how: {{G: LI run fast .}}, he runs fast. A word of degree right after the event always belongs to the event: {{G: MI work much .}}, I work a lot. The quantity of a thing goes after the thing: {{G: MI have work much .}}, I have a lot of work.

**Adverbs** go before the event and after the person: {{G: LI always work .}}, {{G: MA already eat .}}, I have already eaten. They give the shades that other languages put in the verb: {{W: now}} “be doing”, {{V: already}}, {{V: still}}, {{V: again}}, {{V: always}}.

{{V: only}}, {{V: also}}, and {{V: even}} go before what they stress.

## 6. Link words

Place, origin, company, means, topic, or purpose take a link word before the thing: {{V: at}}, {{V: to}}, {{V: from}}, {{V: with}}, {{W: by}} “by means of”, {{V: for}}, {{V: about}}, {{V: through}}, and others in the dictionary.

- {{G: MI live at city with family MO .}}, I live in the city with my family.
- An event after a link word keeps its object: {{G: LA leave without see MO .}}, he left without seeing me.

### What each phrase joins

> **Each phrase joins the last thing left open that can receive it. A comma closes it.**

- After the event, a link phrase belongs **to the event**: {{G: MA see man with glass-see .}}, I saw the man by using glasses.
- To describe the thing, **ci**: {{G: MA see man CI with glass-see .}}, I saw the man who has glasses.
- In the subject, before li, it belongs to the thing: {{G: man with glass-see LI friend MO .}}, the man with glasses is my friend.
- After a comma, the phrase returns to the main sentence: {{G: MI know LA come , because LA tell MO .}}, I know it because he told me. Without the comma: I know that he came because he told me.

In speech, the comma is a pause or the word {{W: closer}}. It is obligatory only when, without it, the phrase would join something else.

## 7. Relatives

- The relative is the **subject**: **ci, ca, cu, ce**. {{G: person CA help MO , LI at here .}}, the person who helped me is here.
- It is **any other part**: **co** + sentence, with its place left empty. {{G: book CO MI read .}}, the book that I read.
- With a link word, that word stays in its place: {{G: house CO MI live at , LI old .}}, the house I live in is old.
- **co** after a word such as “idea” or “news” gives its content: {{G: news CO LA die .}}, the news that he died.
- “What…”: {{G: MI no know thing CO LI want .}}, I do not know what he wants.

If the main event follows the relative, the comma closes it.

## 8. An event as a thing

An event can be subject or object without changing its form: {{G: swim LI good .}}, swimming is good.

Then it behaves as a thing:

- A pronoun after it is its owner: {{G: answer TO LI right .}}, your answer is right.
- A thing after it is what it is about: {{G: make bread LI simple .}}, making bread is simple.
- Who does it, if there is an object or it is long, takes {{V: of}}.

An event in the place of the predicate is always done by the subject. To say that something **is** an event, use {{V: this}} and a colon, or a thing: {{G: work MO LI this : build house .}}, my job is building houses.

## 9. Questions

- **Yes or no:** {{W: q}} at the end. **It is obligatory**; melody alone is not enough. {{G: TI have water q ?}}, do you have water?
- The answer is {{V: yes}} or {{V: no}}.
- **With a question word**, without {{W: q}}: {{V: what}}, {{V: who}} in the place of the answer; {{V: where}}, {{V: when}}, {{V: why}}, {{V: how}} at the start or the end.
  - {{G: TI see who ?}}, whom do you see? {{G: who LA see TO ?}}, who saw you?
  - {{G: why TA leave ?}}, why did you leave?
  - {{G: TI want book what ?}}, which book do you want? {{G: number what of person LA come ?}}, how many people came?
- **Indirect:** {{G: MI no know where LI live .}}, I do not know where he lives. “Whether” is {{V: if}}: {{G: ask LO if LU come .}}, ask him if he will come.

## 10. Orders and wishes

- **Order:** the event without a subject. {{G: wait MO !}}, wait for me! {{G: no fear !}}, do not be afraid!
- **Wish or proposal:** the form in -o before it. {{G: DO go !}}, let's go! {{G: LO rest .}}, let him rest.
- For politeness, {{V: please}} at the start or the end, with a comma.

## 11. Joining sentences

- {{V: and}}, {{V: or}}, {{V: but}}. Without a comma they join things, qualities, or events of the same subject: {{G: LA sit and eat .}}
- With a new subject: a pronoun, or a comma before the joining word. {{G: MA call , but person no LA answer .}}
- Sentence links: {{V: if}}, {{V: because}}, {{V: so}}, {{W: while}} “while, when”, {{V: before}}, {{V: after}}, {{V: until}}.
- A clause that goes first is closed with a comma: {{G: while MA sleep , LA leave .}}, while I slept, he left.

## 12. Time and place

- Before the sentence: {{G: today MI no work .}}, {{G: at night dog sleep .}}
- A bare time word at the start takes a comma, except before a subject pronoun: {{G: night , dog sleep .}}, {{G: day next MU travel .}}
- Elsewhere it takes {{V: at}}: {{G: MU travel at day next .}}
- “Ago” and “in”: {{V: before}} or {{V: after}} + amount of time. {{G: LA die before year two .}}, he died two years ago.

## 13. Comparing

- {{V: more}} and {{V: less}} after the quality; what it is compared with takes {{V: from}}: {{G: dog LI big more from cat .}}, the dog is bigger than the cat.
- {{V: most}}: {{G: house this LI old most .}}, this house is the oldest.
- Equality: {{V: like}}, or {{V: equal}}: {{G: LI big like TO .}}, he is as big as you.
- {{V: too}} and {{V: enough}} also go behind: {{G: water LI hot too .}}, the water is too hot.

## 14. Phrases without an event

They serve as an answer, a title, or a greeting: {{G: book red .}}, {{G: with friend MO .}}, {{G: thank !}}. In them, a link phrase describes the thing.

## 15. What is not marked

Number, gender, what is already known, and aspect are not marked if they do not matter. When they do, there are words: {{W: pl}} “several”, {{V: male}}, {{V: female}}, {{V: this}}, {{V: already}}, {{V: still}}. Certainty takes {{V: maybe}}, {{V: likely}}, {{V: certain}}, or who said it.

## 16. Only one official reading

The joining rule always gives one reading. Without that rule, 72% of the 101 units of the blind sample would have a single structure, and 91% three or fewer. The rule does the rest, so learning it matters; whether people use it well is one of the pending tests.
