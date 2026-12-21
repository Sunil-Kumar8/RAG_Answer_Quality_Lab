# Answer quality across five versions

Faithfulness counts emitted answers. Coverage counts answerable questions receiving an answer.

## 30 new questions including 10 unsupported requests

[Questions](evidence.tsv) · [V1](evidence-v1.tsv) · [V2](evidence-v2.tsv) · [V3](evidence-v3.tsv) · [V4](evidence-v4.tsv) · [V5](evidence-v5.tsv) · [Analysis](EVIDENCE.md)

| Metric | V1 baseline | V2 strict | V3 | V4 | V5 |
|---|---:|---:|---:|---:|---:|
| Hit@1 | 15/20 (75.0%) | 15/20 (75.0%) | 15/20 (75.0%) | 15/20 (75.0%) | 20/20 (100.0%) |
| Hit@3 | 17/20 (85.0%) | 17/20 (85.0%) | 17/20 (85.0%) | 17/20 (85.0%) | 20/20 (100.0%) |
| Faithfulness | 20/21 (95.2%) | 13/13 (100.0%) | 20/20 (100.0%) | 19/19 (100.0%) | 20/20 (100.0%) |
| Exact answer | 10/20 (50.0%) | 6/20 (30.0%) | 12/20 (60.0%) | 12/20 (60.0%) | 19/20 (95.0%) |
| Correct rejection | 2/10 (20.0%) | 3/10 (30.0%) | 3/10 (30.0%) | 4/10 (40.0%) | 9/10 (90.0%) |
| Coverage | 13/20 (65.0%) | 6/20 (30.0%) | 13/20 (65.0%) | 13/20 (65.0%) | 19/20 (95.0%) |

## Historical V1–V4 evaluation (used for V5 development)

[Questions](scope.tsv) · [V1](scope-v1.tsv) · [V2](scope-v2.tsv) · [V3](scope-v3.tsv) · [V4](scope-v4.tsv) · [Analysis](SCOPE.md)

| Metric | V1 baseline | V2 strict | V3 | V4 |
|---|---:|---:|---:|---:|
| Hit@1 | 17/20 (85.0%) | 17/20 (85.0%) | 19/20 (95.0%) | 19/20 (95.0%) |
| Hit@3 | 17/20 (85.0%) | 17/20 (85.0%) | 19/20 (95.0%) | 19/20 (95.0%) |
| Faithfulness | 19/20 (95.0%) | 13/13 (100.0%) | 23/23 (100.0%) | 21/21 (100.0%) |
| Exact answer | 11/20 (55.0%) | 8/20 (40.0%) | 15/20 (75.0%) | 19/20 (95.0%) |
| Correct rejection | 2/10 (20.0%) | 5/10 (50.0%) | 2/10 (20.0%) | 8/10 (80.0%) |
| Coverage | 12/20 (60.0%) | 8/20 (40.0%) | 15/20 (75.0%) | 19/20 (95.0%) |

## Historical V1–V3 evaluation (used for V4 development)

[Questions](fresh.tsv) · [V1](fresh-v1.tsv) · [V2](fresh-v2.tsv) · [V3](fresh-v3.tsv) · [Analysis](FRESH.md)

| Metric | V1 baseline | V2 strict | V3 |
|---|---:|---:|---:|
| Hit@1 | 21/24 (87.5%) | 22/24 (91.7%) | 23/24 (95.8%) |
| Hit@3 | 23/24 (95.8%) | 23/24 (95.8%) | 24/24 (100.0%) |
| Faithfulness | 21/22 (95.5%) | 12/12 (100.0%) | 21/21 (100.0%) |
| Exact answer | 19/24 (79.2%) | 11/24 (45.8%) | 19/24 (79.2%) |
| Correct rejection | 4/6 (66.7%) | 5/6 (83.3%) | 4/6 (66.7%) |
| Coverage | 20/24 (83.3%) | 11/24 (45.8%) | 19/24 (79.2%) |


## Historical V1 and V2 comparisons

All three older sets informed V3 development.

Both versions use the same guides and scoring rules. Changes are in percentage points.

Faithfulness counts emitted answers. Coverage counts answerable questions that received an answer.

## 30 held-out questions (no tuning)

[Before](heldout-baseline.tsv) · [After](heldout-trace.tsv)

| Metric | Before | After | Change (pp) |
|---|---:|---:|---:|
| Hit@1 | 20/24 (83.3%) | 20/24 (83.3%) | +0.0 |
| Hit@3 | 23/24 (95.8%) | 23/24 (95.8%) | +0.0 |
| Faithfulness | 22/25 (88.0%) | 15/15 (100.0%) | +12.0 |
| Exact answer | 17/24 (70.8%) | 13/24 (54.2%) | -16.7 |
| Correct rejection | 3/6 (50.0%) | 5/6 (83.3%) | +33.3 |
| Coverage | 22/24 (91.7%) | 14/24 (58.3%) | -33.3 |

## Original 36 cases (used for tuning)

[Before](baseline.tsv) · [After](trace.tsv)

| Metric | Before | After | Change (pp) |
|---|---:|---:|---:|
| Hit@1 | 28/32 (87.5%) | 32/32 (100.0%) | +12.5 |
| Hit@3 | 30/32 (93.8%) | 32/32 (100.0%) | +6.2 |
| Faithfulness | 28/31 (90.3%) | 32/32 (100.0%) | +9.7 |
| Exact answer | 27/32 (84.4%) | 32/32 (100.0%) | +15.6 |
| Correct rejection | 2/4 (50.0%) | 4/4 (100.0%) | +50.0 |
| Coverage | 29/32 (90.6%) | 32/32 (100.0%) | +9.4 |

## 12 additional stress cases (used for tuning)

[Before](stress-baseline.tsv) · [After](stress-trace.tsv)

| Metric | Before | After | Change (pp) |
|---|---:|---:|---:|
| Hit@1 | 5/8 (62.5%) | 7/8 (87.5%) | +25.0 |
| Hit@3 | 6/8 (75.0%) | 7/8 (87.5%) | +12.5 |
| Faithfulness | 6/8 (75.0%) | 7/7 (100.0%) | +25.0 |
| Exact answer | 2/8 (25.0%) | 7/8 (87.5%) | +62.5 |
| Correct rejection | 1/4 (25.0%) | 4/4 (100.0%) | +75.0 |
| Coverage | 5/8 (62.5%) | 7/8 (87.5%) | +25.0 |
