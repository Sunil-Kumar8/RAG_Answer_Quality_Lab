# V5 recovered plural names but missed an implicit pickup request

On the [same 30 questions](evidence.tsv), V5 answered 19 of 20 answerable requests correctly, up from 12 for V4. It rejected nine of ten unsupported requests, up from four. Coverage rose from 13/20 to 19/20. Both versions had 100% citation support. [Results and all five prediction traces](results.md)

## What changed from V4

**Eight gains and one regression.** V5 recognized plural catalog terms in Q1, Q3, Q5, Q7, Q10, Q12, Q13 and Q16. Seven had previously triggered abstention. In Q12, V4 gave the pickup office for a projector instead of its screen. Both use the same office, but the subject was wrong. V5 ranked the intended guide first in all 20 cases. V1 through V4 each did so in 15.

**Five additional rejections.** V4 gave pickup locations for questions about a volume control, model number and charging port (Q21, Q23 and Q26). V5 declined those requests. It also declined to confirm an unlisted guitar case and puzzle mat (Q22 and Q27). It still answered the four positive accessory checks about a microphone, headphones, HDMI cable and bobbins (Q2, Q6, Q11 and Q19).

## Two remaining failures

**Q15 — lost pickup answer.** “Where do I go for a telescope before our astronomy outing?” retrieved the telescope guide first. V4 correctly gave the science room. V5 required an explicit pickup cue and rejected “where do I go for.” The stricter rule improved overall rejection while losing this valid answer. A future test could pair implicit borrowing phrases with questions about where to use or repair equipment.

**Q25 — unsupported accessory.** “Which batteries are included with the board game?” received “a rulebook.” V5 treats questions starting with “which” as open requests for a list. It missed the restriction to batteries. The rulebook appears in the cited guide, so the claim passes the faithfulness check. The guide establishes nothing about batteries. A future version should verify requested accessory categories as well as yes/no questions, and avoid inferring absence from silence.

## Evaluation protocol

Codex [froze V5](https://github.com/Sunil-Kumar8/RAG_Answer_Quality_Lab/commit/08cf82b03e73add910cfb7b5cd5248aac14aad9f) after checking all 138 earlier questions, including V4’s three misses. Codex then wrote and [committed 30 questions with labels](https://github.com/Sunil-Kumar8/RAG_Answer_Quality_Lab/commit/3154d1af9c1f58eb9319bd640d74d36ea79a63fe) before scoring. No pipelines were changed afterward. Run `python3 evaluate.py` to reproduce the comparison. Q numbers count data rows starting at one.

The [split test](test_evidence_split.py) checks normalized wording against all earlier questions and validates the labels. The guides are familiar. Codex designed the questions with knowledge of the rules and deliberately emphasized plurals and accessory evidence. This measures the targeted fixes. It cannot establish the same gains on independent user traffic. Each unsupported question moves rejection by ten percentage points.
