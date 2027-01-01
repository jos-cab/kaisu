# Benchmarks

Does Kaisu say the same in less space and time than other languages? In what kinds of content, and at what cost?

| File | Content |
| --- | --- |
| [REPORT.md](REPORT.md) | The answer, with tables, charts, examples and limits |
| [METHODOLOGY.md](METHODOLOGY.md) | Corpus, translations, definitions of the metrics |
| [PREREGISTRATION.md](PREREGISTRATION.md) | The protocol, written before translating into Kaisu |
| `corpus/parallel.tsv` | 218 meanings in seven languages, with sources |
| `corpus/translation-notes.tsv` | Every paraphrase, compound and lost nuance |
| `corpus/corrections.tsv` | Every change made after the first Kaisu version |
| `corpus/review.tsv` | Every candidate left out, with the reason |
| `data/spoken/` | The words of each sentence with their syllables and phonemes |
| `data/ud/` | Grammatical analysis of five languages |
| `results/` | [tables.md](results/tables.md), [causes.md](results/causes.md), `summary.json`, `per-item.csv`, figures |

## Repeat the results

Python 3.11 or later and nothing else:

```
python3 benchmarks/scripts/measure.py     # about 10 seconds; rewrites results/
python3 benchmarks/scripts/explain.py     # where the syllables go
python3 benchmarks/scripts/plot.py        # the four figures
```

The bootstrap has a fixed seed, so the files come out identical. `tests/test_benchmarks.py` checks it.

Two steps need more and are only for rebuilding the stored data:

- `prepare_spoken.py CMUDICT.txt` counts syllables and phonemes. It needs `num2words`, `pypinyin`, `jieba` and the [CMU Pronouncing Dictionary](https://github.com/cmusphinx/cmudict).
- `fetch_ud.py` analyses the sentences with the public UDPipe 2 service.

`sample_corpus.py` documents how the sentences were drawn; it needs the downloads of Tatoeba and FLORES-200.

## Add a language or a sentence

Add a column to `corpus/parallel.tsv` with a human translation, add its counter to `prepare_spoken.py`, and run everything again. Do not remove the meanings in which Kaisu loses, and do not change the language to improve a result: changes to the language need a decision of their own.
