# RAG Answer Quality Lab

**Can a cited answer be faithful and still be wrong?** A borrower asks which batteries come with a board game. The assistant replies “a rulebook” and cites the [right guide](docs/board-game.md). The guide confirms the rulebook. It says nothing about batteries.

This project uses a small library catalog to measure that gap. It runs offline with Python 3.9+ and the standard library.

## Try it

[Open the live demo](https://sunil-kumar8.github.io/RAG_Answer_Quality_Lab/) to compare all five versions. Pick an item for instant details or switch to Hinglish for guidance. Quick answers are precomputed with V5. Run `python3 build_quick.py` after editing the catalog. The first custom question downloads Python via Pyodide from jsDelivr. Questions run in your browser. Codex wrote the HTML and JavaScript demo.

For offline use, clone the project and run the Python CLI.

```sh
git clone https://github.com/Sunil-Kumar8/RAG_Answer_Quality_Lab.git
cd RAG_Answer_Quality_Lab
python3 v5.py "What comes with the telescope?"
python3 evaluate.py --errors
```

The first answer is `Telescope — includes: a star chart. [docs/telescope.md]`. The second command runs the latest 30 questions and shows the evidence, expected answer and prediction for each V5 mistake. It leaves the published files untouched.

To rebuild the [results tables](results.md) and 18 prediction files, then run the tests, use

```sh
python3 evaluate.py
python3 -m unittest
```

## What the scores mean

The [latest set](evidence.tsv) contains 20 answerable questions and 10 requests the guides cannot resolve. V1 is the BM25 baseline. V5 adds catalog aliases, plural handling and checks for whether the question can be answered from a guide.

| Measure | V1 | V5 |
|---|---:|---:|
| Intended guide ranked first | 15/20 | 20/20 |
| Intended guide in top three | 17/20 | 20/20 |
| Exact answers | 10/20 | 19/20 |
| Answerable questions attempted | 13/20 | 19/20 |
| Unsupported requests declined | 2/10 | 9/10 |
| Claims supported by their citation | 20/21 | 20/20 |

V5 found every intended guide. It still missed two requests. It declined a valid telescope pickup question and answered the board-game question above. [Read the one-page failure analysis](EVIDENCE.md) or [inspect all 30 predictions](evidence-v5.tsv).

## How it works

1. Each of the [24 fictional guides](docs) is one passage. [BM25](lab.py) ranks titles and field values. Catalog matching can move a recognized item to the top.
2. [V5](v5.py) checks the requested item and field against the top three passages. It formats a single fact and citation or abstains. Generation uses rules and templates. No LLM runs at inference time.
3. [The evaluator](evaluate.py) checks the subject, field and value against the cited passage for faithfulness and against the labeled answer for accuracy. Abstentions count as misses on answerable questions and are excluded from faithfulness. Unsupported requests are scored separately.

## AI use and limitations

The project brief specified the retrieval and faithfulness metrics and requested successive versions and fresh evaluations. **OpenAI Codex** wrote the Python implementations, evaluator, tests, fictional guides, questions, expected answers, README and failure analyses. Codex also ran the tests and evaluation. The Python scripts calculate the scores directly from the predictions.

The same AI tool wrote the rules and the evaluation questions. The [V5 code](https://github.com/Sunil-Kumar8/RAG_Answer_Quality_Lab/commit/08cf82b03e73add910cfb7b5cd5248aac14aad9f) was frozen before the [last 30 labels](https://github.com/Sunil-Kumar8/RAG_Answer_Quality_Lab/commit/3154d1af9c1f58eb9319bd640d74d36ea79a63fe) were written. The other 138 questions informed development. The latest set deliberately stresses plural names and accessories. An independent test with real borrower questions would be needed to estimate performance outside this catalog.
