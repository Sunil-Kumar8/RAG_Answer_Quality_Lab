# RAG Answer Quality Lab

A library lending assistant over [24 original, fictional guides](docs). Ask about a loan period, pickup location or included accessory. Python 3.9+ is the only dependency. No API key, model download or network access is required.

## [Five-version comparison](results.md)

On [30 new questions](evidence.tsv), V5 improved exact answers from 12/20 to 19/20 and correct rejections from 4/10 to 9/10 versus V4. Coverage rose from 65% to 95%. All 20 emitted claims matched their citations. V5 lost one valid telescope answer and gave an irrelevant answer about batteries. See the [failure analysis and split protocol](EVIDENCE.md).

### Earlier V1–V4 comparison

All 138 earlier examples informed V5 development.

On [30 new questions](scope.tsv), V4 rejected 8/10 unsupported requests, up from 2/10 for V3. Coverage and exact accuracy both rose from 15/20 to 19/20. Citation support stayed at 100%. The two unsupported responses gave true facts that missed the question. See the [failure analysis and split protocol](SCOPE.md).

### Earlier V1–V3 comparison

All 108 earlier questions informed V4 development.

On [30 fresh questions](fresh.tsv), V3 raised coverage and exact accuracy from 11/24 to 19/24 versus V2. Citation support stayed at 100% (21/21 for V3). V3 tied V1 on exact answers and declined four of six unsupported questions. See the [failure analysis and evaluation protocol](FRESH.md).

### Earlier V1 and V2 comparisons

All earlier sets informed V3 development.

**Held-out results.** On [30 unseen questions](heldout.tsv), Hit@1 stayed at 20/24. Citation faithfulness rose from 22/25 to 15/15, while exact answers fell from 17/24 to 13/24. The revised assistant abstained on ten answerable questions. See the [held-out failure analysis](HELDOUT.md) for the paired comparison and freeze history.

**Development results.** On the original questions, Hit@1 rose from 87.5% to 100% and citation faithfulness from 90.3% to 100%. The assistant answered all 32 answerable questions and rejected all four unsupported requests. On [12 additional stress cases](challenge.tsv), it answered seven of eight answerable questions correctly. Both sets informed development. These are regression results on a small synthetic catalog.

## Run

From the repository root, run

```sh
python3 v5.py "What comes with the telescope?"
python3 evaluate.py
python3 -m unittest
```

The first command prints `Telescope — includes: a star chart. [docs/telescope.md]`.
The second command runs all five versions on evidence.tsv and reproduces the earlier comparisons. It rewrites the [results table](results.md) and 18 linked traces. See [development failure analysis](FAILURES.md) for examples.

## Pipeline

Each Markdown guide is one passage. All versions use BM25 over titles and field values with k1 = 1.2 and b = 0.75. Only positive matches qualify. Ties use filename order.

- **V1** uses the [original ranking and answer rules](https://github.com/Sunil-Kumar8/RAG_Answer_Quality_Lab/tree/e052bdfb9e56eed4841af7da37fa0739bdc1d61c). It combines a title inferred from the question with the first result's value.
- **V2** normalizes catalog aliases and reversed compound names, then promotes a single resolved item within BM25 results. A unique included accessory can also identify the item. Multiple named items, unrecognized item suffixes and missing evidence trigger abstention. The generator extracts the title, field value and citation from one matching top-three guide. Return questions yield a loan duration.

- **V3** expands catalog aliases, handles some exclusions and accepts more wording after a title. It checks for a single supported intent separately and extracts the answer only from the identified guide in the retrieved context.

- **V4** checks whether a location or duration request concerns borrowing, recognizes additional loan and accessory phrases, and reuses V3’s catalog matching and citation format.

- **V5** maps plural catalog terms to their base forms, checks that location questions concern pickup, and requires evidence for named accessories in yes/no requests.

All versions use templates and intent rules without an LLM.

## Evaluation

[Cases](cases.tsv) contains one direct question per guide, eight harder variants and four unsupported questions marked with a dash. Each answerable row specifies one intended document, field and value. These hand-written labels are a small diagnostic set. Some variants are ambiguous.

- Hit@k counts answerable questions with the intended file in the first k results.
- Faithfulness checks every emitted claim, including responses to unsupported questions. The cited passage must be retrieved and match the subject, field and value together. Abstentions are excluded. This exact check depends on the structured format.
- Exact answer compares the same three components with the gold answer independently of citation. Abstentions count as misses on answerable questions.
- Coverage is the fraction of answerable questions that receive an answer.
- Correct rejection measures abstention on unsupported questions only.

To extend the corpus, copy a guide's format with a unique title and filename, add labeled rows to cases.tsv and rerun the tests and evaluation.
