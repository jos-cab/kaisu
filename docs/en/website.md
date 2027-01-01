# The website

[jos-cab.github.io/kaisu](https://jos-cab.github.io/kaisu/) is the public platform of Kaisu: course, dictionary, translator, voice and comparison. It is a site of files, with no server, no accounts, no cookies and no measuring of visitors.

## Where each thing comes from

Nothing is written twice. `site/build.py` puts the pages together from the official sources:

| Part of the site | Source |
| --- | --- |
| The twelve lessons | `docs/source/es/manual.md`, cut by headings. If the manual gains a section that no lesson uses, the build fails |
| Exercises | `examples/`, the dictionary and the tables of the manual |
| Dictionary | `dictionary/dictionary.json` |
| Translator | `tools/translator/src/` |
| Comparison | `benchmarks/results/` and `benchmarks/corpus/` |
| Signs | `script-assets/spec/glyphs.json` |
| Official documents | `docs/source/` |
| Home, Writing, Sounds and About | `site/builder/` and `site/content/`, with examples checked by the grammar |

## Technologies

Python without dependencies to build, and HTML, CSS and JavaScript without frameworks or bundler on the page. It was chosen because the site is mostly text, because the rest of the repository is already Python, and because in ten years it will still work without updating anything.

```
site/
  build.py        builds site/dist
  builder/        templates, document converter, lessons, signs
  content/        texts of the site's own
  css/            identity and components
  js/             app (shared), signs, learn, dictionary, translate/, voice/
  audio/ fonts/ static/
  dist/           result; not kept in the repository
```

| Part | Separation |
| --- | --- |
| Interface | `js/*.js`, `css/` |
| Translator engine | `tools/translator/src/`, in a separate process of the browser |
| Phonetic engine | `js/voice/` |
| Data | `dist/data/`, generated |

## Identity: two inks

Every syllable of Kaisu is a consonant over a vowel. The site is printed with those two inks: **blue for the consonant, vermilion for the vowel**. In the table of person and tense the colour teaches the rule: the consonant says who, the vowel says when.

- **Logo:** the name written in its own signs, with the tall bar that marks a name.
- **Measures:** those of the signs. Stroke 1, width 4, height 7.75.
- **Type:** Atkinson Hyperlegible Next, made to tell similar letters apart; Kaisu Fonética, a subset of Andika with the phonetic symbols.
- **Navigation:** each section carries its word in Kaisu, always an official word.
- **Light and dark,** with a minimum contrast of 4.5 to 1 in text.

## Building and viewing

```
python3 site/build.py
python3 -m http.server -d site/dist 8000
```

Addresses are relative: it works the same at the root or under `/kaisu/`.

## Publishing

`.github/workflows/site.yml` runs on every push to `main` and also by hand, from the Actions tab. It runs the tests, builds the site and deploys it to GitHub Pages. If a test fails nothing is published and the previous version stays. It uses no personal keys, and the actions are fixed by their exact identifier.

**Going back:** in Actions, open an earlier correct run and press “Re-run all jobs”; or undo the change with `git revert` and push it.

## Maintenance

| To change | Edit | Then |
| --- | --- | --- |
| A lesson | `docs/source/es/manual.md` | `tools/build_docs.py` |
| A word | The procedure in [Notion and GitHub](sync.md) | Everything that page says |
| A text of the site | `site/content/` or `site/builder/pages.py` | `site/build.py` |
| The voice | [The voice](voice.md) | `tools/voice/pack.py` |
| The actions | Dependabot opens one pull request a month | Review it |

The browser keeps the site for use without a connection. Each build changes the version number of that copy, and visitors get the new one on their next visit.

## Limits

- The course and the tools are in Spanish. The documents and the manual are in English.
- The dictionary search goes by word and by meaning in Spanish, not by similar meaning.
- Only recent Chrome, Firefox and Safari: JavaScript modules and Web Audio.
