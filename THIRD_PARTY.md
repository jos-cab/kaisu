# Material by others

Kaisu's own licences are in [LICENSES.md](LICENSES.md). These files contain or derive from material by other people, under **its** licence.

| Material | Where | Licence | What it means for you |
| --- | --- | --- | --- |
| [Tatoeba](https://tatoeba.org) sentences. The source column gives the number of each one; its page names the authors | `benchmarks/corpus/`, `benchmarks/data/`, `tests/corpus/`, `tools/translator/*-sample.tsv`; some examples on the website | [CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/) | Credit Tatoeba and its authors |
| [FLORES-200](https://github.com/facebookresearch/flores) passages: the rows whose source begins with `flores`, `dev` or `devtest` | `benchmarks/corpus/`, `benchmarks/data/`, `tests/corpus/` | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | Their translations into Kaisu are derived works: **CC BY-SA 4.0**, not CC BY |
| Grammatical analysis by [UDPipe 2](https://ufal.mff.cuni.cz/udpipe/2), Universal Dependencies 2.12 models | `benchmarks/data/ud/` | The models are [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) | Treat these files as **non-commercial**. Nothing else uses them: not the dictionary, the programs, the translator or the website |
| [CMU Pronouncing Dictionary](https://github.com/cmusphinx/cmudict): pronunciation of the words in the corpus | `benchmarks/data/spoken/en.tsv` | BSD-style, © Carnegie Mellon University | Keep the notice |
| [WALS Online](https://wals.info), Dryer and Haspelmath (eds.): values of some features | `benchmarks/data/wals.tsv` | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | Credit WALS |
| Word frequencies: estimates per concept, computed from film subtitles and from [wordfreq](https://github.com/rspeer/wordfreq) | `dictionary/frequencies.csv`, field `per_million` | The original lists are not included | |
| [Atkinson Hyperlegible Next](https://github.com/googlefonts/atkinson-hyperlegible-next), Braille Institute and its project authors | `site/fonts/` | [SIL OFL 1.1](site/fonts/OFL-Atkinson.txt) | Keep the licence with the files |
| [Andika](https://software.sil.org/andika/), SIL International. The files are a subset with the letters and phonetic symbols that the site uses. “Andika” is a reserved font name, so the subset is called *Kaisu Fonética* | `site/fonts/` | [SIL OFL 1.1](site/fonts/OFL-Andika.txt) | Keep the licence with the files |
| The voice that generated the audio: [`es_ES-davefx-medium`](https://huggingface.co/rhasspy/piper-voices/tree/main/es/es_ES/davefx/medium), from Piper | `site/audio/` holds only its output. The model is not included | Training data CC0 | Nothing required |

Some sentences used in the first measurements come from talks whose licence does not allow copying them here. They are not included, and [Validation](docs/en/validation.md) says which figures depend on them.
