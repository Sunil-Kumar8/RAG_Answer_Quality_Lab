# V3 recovered eight correct answers overall versus V2

On [30 fresh questions](fresh.tsv), V3 answered 19 of 24 answerable questions correctly, up from 11 for V2. Every answer V3 gave on those 24 was correct. All 21 claims it emitted across the full set matched their citations, including two that missed the point of the question. [Full results and traces](results.md)

## Protocol

The previous 78 cases, including the earlier holdout, informed V3 development. Codex [froze V3](https://github.com/Sunil-Kumar8/RAG_Answer_Quality_Lab/commit/ad34872c2d4e707c0b6e7651efbd4c352cc0eaca) before writing and [publishing the new labels](https://github.com/Sunil-Kumar8/RAG_Answer_Quality_Lab/commit/fcb795ebd4c0e4be048f36c16c955d020cc03dd2). No pipeline was tuned after that. The same scoring functions evaluated all three.

The fresh set includes one question per guide and six unsupported requests. Fourteen guide and field combinations were new, and ten were familiar facts in new wording. The [split test](test_fresh.py) checks these counts, label consistency and normalized question overlap. Codex wrote the questions with knowledge of the catalog and pipelines. This small sample cannot establish performance on independently collected traffic.

## Where the gains came from

V3 recovered nine V2 misses and lost one previously correct answer. Q numbers count data rows starting at one.

- Q2, Q7, Q13, Q15 and Q17 now accept natural continuations after an item name. Q4, Q14 and Q23 use synonyms such as “camcorder.” Q10 recognizes “which counter” as a pickup request.
- V3 tied V1 on exact answers. It gained Q10 and Q14 but lost Q16 and Q21. V1 also got Q19 right by coincidence. It cited the laptop stand for laptop pickup, and both share the help desk.
- V3 retrieved every intended guide in its top three. It still abstained on five answerable questions. Q11 and Q16 mention two tablet titles, and the resolver could not select one. Q5 (“supply alongside”), Q12 (“maximum checkout time”) and Q21 (“borrowing limit in days”) missed the intent rules. V2 accepted “days” alone, whereas V3 requires more context.

## Why 100% faithfulness still permits wrong answers

Q25 asked about charging time. V3 cited the tablet’s seven-day loan. Q26 asked where to buy a guitar. V3 supplied its pickup room. Both facts are supported, but neither answers the request. V3 declined four of six unsupported requests, down from five for V2.

The next experiment should distinguish buying from collecting and charging from borrowing before extracting a field. It should also measure whether asking for clarification resolves ambiguous titles. Use another fresh split to test those changes.
