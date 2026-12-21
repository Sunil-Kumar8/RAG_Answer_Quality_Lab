# V4 rejected six more unsupported requests and recovered four answers

On the [new 30-question set](scope.tsv), V4 preserved every correct answer and rejection from V3. It answered 19 of 20 answerable questions correctly and declined eight of ten unsupported requests. All 21 emitted claims matched their citations. [Compare all four versions and inspect the traces](results.md).

## What changed

V1 rejected two unsupported questions. V2 rejected five but answered only eight of the 20 answerable questions. V3 restored coverage to 15/20 while making eight unsupported attempts. V4 kept V3’s single-guide extraction and added checks on what the borrower was asking for.

- **Six additional rejections.** V3 treated buying a game, getting a guitar repaired and downloading software as pickup requests (Q21, Q23, Q26). It treated puzzle completion time, keyboard battery life and a laptop waitlist as loan periods (Q22, Q24, Q27). V4 detected these other uses of location and duration language.
- **Four additional correct answers.** V3 already ranked the right guide first for Q2, Q6, Q11 and Q19. V4 recognized “loan length,” “extras,” “checkout limit” and “how much time.” These gains came from interpreting the request. Hit@1 and Hit@3 stayed at 19/20.
- **No lost answers on this split.** None of V3’s 15 correct answers became abstentions. This matters because declining hard questions can inflate citation support.

## Three remaining failures

**Q8, a missed pickup.** “Stands for laptops” contained neither singular title token. BM25 returned unrelated guides and V4 abstained. Normalizing plural nouns before title matching could help.

**Q28, the wrong location.** The question asked where a projector’s serial number is printed. V4 gave the pickup office. The location rule still accepts some uses of “where” without evidence of borrowing intent.

**Q29, an unverified accessory.** The borrower asked whether the camera kit includes waterproof housing. V4 listed the spare battery. The guide does not say whether the list is exhaustive, so the label requires abstention. A better check would distinguish requests for a list from requests to confirm a specific accessory.

The last two claims are supported by the guides but irrelevant to the requests. This explains how 100% citation faithfulness can coexist with two incorrect responses. A future test should also probe false rejections when a blocked term appears in background context.

## Protocol and limits

Codex [froze V4](https://github.com/Sunil-Kumar8/RAG_Answer_Quality_Lab/commit/b1692ebe6169c2b0454cae1447a192412c25d04d) after using all 108 previous examples for development. Codex then wrote and [committed the new labels](https://github.com/Sunil-Kumar8/RAG_Answer_Quality_Lab/commit/249930bde6313e2d5c00c72d02817d9b52467460) before scoring. No pipeline changed afterward. Run `python3 evaluate.py` to reproduce the comparison. Question numbers start at one after the header.

The [split check](test_scope_split.py) verifies distinct normalized wording and catalog labels. The facts and guides are familiar. Codex knew the rules when writing the questions, so this is a targeted diagnostic with related phrasing, not an independent estimate of user traffic. The set deliberately includes ten unsupported requests instead of the previous six. One unsupported example moves the rejection rate by ten percentage points. Compare versions within this set.
