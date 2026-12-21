# RAG Answer Quality Lab

A library lending assistant over [24 original, fictional guides](docs). Ask about a loan period, pickup location or included accessory. Python 3.9+ is the only dependency. No API key, model download or network access is required.

## Run

From the repository root, run

```sh
python3 lab.py "What comes with the telescope?"
python3 evaluate.py
python3 -m unittest
```

The first command prints `Telescope — includes: a star chart. [docs/telescope.md]`.
The second rewrites the [results table](results.md) and [question-level trace](trace.tsv). See [failure analysis](FAILURES.md) for examples.

## Pipeline

Each Markdown file is one passage. BM25 ranks titles and field values with k1 = 1.2 and b = 0.75. Only positive matches qualify. Ties use filename order. The generator receives up to three passages and uses the first for its value and citation. It detects a field with regular expressions and uses the longest catalog title in the question as subject, falling back to the retrieved title. Missing intent or evidence triggers abstention. This is a deterministic template generator without an LLM.

## Evaluation

[Cases](cases.tsv) contains one direct question per guide, eight harder variants and four unsupported questions marked with a dash. Each answerable row specifies one intended document, field and value. These hand-written labels are a small diagnostic set. Some variants are ambiguous.

- Hit@k counts answerable questions with the intended file in the first k results.
- Faithfulness checks every emitted claim, including responses to unsupported questions. The cited passage must be retrieved and match the subject, field and value together. Abstentions are excluded. This exact check depends on the structured format.
- Exact answer compares the same three components with the gold answer independently of citation. Abstentions count as misses on answerable questions.
- Correct rejection measures abstention on unsupported questions only.

To extend the corpus, copy a guide's format with a unique title and filename, add labeled rows to cases.tsv and rerun the tests and evaluation.
