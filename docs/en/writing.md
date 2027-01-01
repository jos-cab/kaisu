# Column script 2.0

Decisions: CLD-29 and CLD-37. Program: `kaisu/script/`. Standard: `script-assets/spec/`.

The text in Latin letters is the **canonical** form. The script says the same, syllable by syllable, and a program converts one into the other without loss.

![The signs](../../script-assets/charts/1-signs-en.png)

## 1. The syllable

Each syllable is **one column**:

- **The consonant on top. The vowel at the bottom.**
- **On the right, what is added:** at the top, the *j* or *w* that follows the consonant; at the bottom, the final *n, l*, or *k*.

| | Strokes |
| --- | --- |
| Consonants | p portal · t hammer · k wedge · b closed portal · d hammer with base · g closed wedge · m rails · n cross · l post · j high corner · w high wave · h bar · c arc · s diamond |
| Vowels | i corner · e fork · a ramp · o loop · u wave · ai ramp with base · au ramp with roof · oi post and ring |
| Additions | j post at the top · w bar at the top · l post at the bottom · n bar at the bottom · k hook at the bottom |

**To remember:** b, d, g are p, t, k **closed**.

## 2. Words and names

- A small gap between the syllables of a word; more than double between words. The diamond of *s* confirms that the word goes on.
- A **name** begins with a tall bar; in Latin letters, with a capital.
- A hyphen joins the parts of a compound.

## 3. Punctuation and numbers

The comma, period, colon, question mark, exclamation mark, quotation marks, and parentheses have their normal use. The question mark does not replace the word **hjan**: both are always present.

The digits are ten signs of their own, in base ten. There is notation for algebra and chemistry. A foreign text is kept between ‹ ›.

![Sentences](../../script-assets/charts/2-sentences-en.png)

## 4. Orientation

A line can be rotated or mirrored: the shape of the signs shows its orientation. The program reads all eight. Known limit: an isolated line made only of words with initial *w* and *h* has no height reference.

## 5. Using it

```
python3 -m kaisu draw "mi wal man." -o output.svg
```

- **Font:** `script-assets/font/Columna-Regular.ttf` and `Columna-Amplia.ttf`, with more space. Type in Latin letters and the font forms the columns.
- **Internal code:** one to three bytes for each syllable. It uses a private area of Unicode: it is **not** an official encoding.

## 6. What is known and what is not

- **Checked by program:** the 447 syllable signs are different; the font and the drawing agree; they are read back from the image without errors.
- **Measured:** the same content takes 69% less line than with the previous script and language.
- **Not tested with people:** legibility, learning, speed, handwriting, and dyslexia. **It is not validated for dyslexia.**
