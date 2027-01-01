# Licences

## Kaisu

**No licence has been chosen.** The language, its documents, dictionary, script, font and programs are © their author, all rights reserved. Choosing a licence is for the author, and should be done before making this repository public.

## Data by others

These files contain or derive from material by others, under its own licence.

| Material | Where | Licence |
| --- | --- | --- |
| [Tatoeba](https://tatoeba.org) sentences. The source column gives the number of each one; its page names the authors | `benchmarks/corpus/`, `benchmarks/data/`, `tests/corpus/`, `tools/translator/unseen-sample.tsv` | [CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/) |
| [FLORES-200](https://github.com/facebookresearch/flores) passages | `benchmarks/corpus/`, `benchmarks/data/`, `tests/corpus/` | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Translations into Kaisu are derived works: if published, they go under the same licence |
| Grammatical analysis by [UDPipe 2](https://ufal.mff.cuni.cz/udpipe/2), Universal Dependencies 2.12 models | `benchmarks/data/ud/` | The models are [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/): non-commercial |
| [CMU Pronouncing Dictionary](https://github.com/cmusphinx/cmudict): pronunciation of the words in the corpus | `benchmarks/data/spoken/en.tsv` | BSD-style, © Carnegie Mellon University |
| [WALS Online](https://wals.info), Dryer and Haspelmath (eds.): values of some features | `benchmarks/data/wals.tsv` | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| Word frequencies: estimates per concept, computed from film subtitles and from [wordfreq](https://github.com/rspeer/wordfreq) | `dictionary/frequencies.csv`, field `per_million` | The original lists are not included |

Some sentences used in the first measurements come from talks whose licence does not allow copying them here. They are not included, and [Validation](docs/en/validation.md) says which figures depend on them.
