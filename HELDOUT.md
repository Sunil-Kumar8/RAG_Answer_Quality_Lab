# Held-out evaluation

The revised assistant produced fewer unsupported claims, but it answered fewer questions correctly. Both versions ranked the intended guide first on 20 of 24 answerable questions and in the top three on 23. The aggregate retrieval gains seen during development did not carry over.

## Protocol

Codex authored [30 new questions](heldout.tsv) after development and [committed the labels](https://github.com/Sunil-Kumar8/RAG_Answer_Quality_Lab/commit/215f5493837aeacbb112d3e0fee02572fa3e7af4) before scoring. The [split test](test_heldout.py) checks normalized question uniqueness against the 48 development examples. Each of the 24 answerable cases targets a distinct guide and field combination absent from development. The other six ask for unsupported information. The guides themselves are unchanged.

Both pipelines and all scoring rules come from [the frozen version](https://github.com/Sunil-Kumar8/RAG_Answer_Quality_Lab/commit/fe33108be1db9378dfffca25660f00f07d768b28). Only the dataset list changed in the evaluator. Run `python3 evaluate.py` to reproduce the [table](results.md), [baseline trace](heldout-baseline.tsv) and [revised trace](heldout-trace.tsv). Question numbers below count data rows starting at 1.

## Why exact answers fell from 17 to 13

- **Six losses.** The baseline answered Q4, Q5, Q6, Q13, Q16 and Q20 correctly. The revised version retrieved the correct guide first for every one, then abstained. Its title rules reject ordinary continuations such as “come with,” “before class” and “back.” They also miss “USB mic” and the separated words “podcast” and “kit.”
- **Two gains.** The revised version resolved “stand for my laptop” and “graphics tablet” (Q8 and Q10). The first fixed a subject mismatch. The second moved the drawing tablet to first place.
- **Five shared misses.** Q9 and Q11 use contrast or exclusion, which neither pipeline interprets reliably. Q18 (“gardening implements”) retrieved nothing. Q21 (“Which desk issues…”) missed the pickup intent. On Q12 the revised ranker promoted the projector above its screen, offsetting the retrieval gain on Q10. Both guides list the events office, but exact scoring requires the requested item too.

## What 100% citation support misses

All 15 revised answers matched their citations. Two still failed the task. Q12 cited the wrong item, and Q25 gave the standard 14-day telescope loan when asked about extensions. The telescope guide does not establish an extension policy. The revised assistant correctly declined two other unsupported requests that fooled the baseline, about after-hours returns and a standalone replacement adapter.

Coverage fell from 22/24 to 14/24. The revised version is preferable for avoiding unsupported citations in this sample. The baseline supplied more correct answers. These are small, AI-generated cases from a known catalog, and only six test rejection. Future work should separate item recognition from intent detection and use a fresh split after any tuning.
