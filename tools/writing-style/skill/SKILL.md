---
name: writing-style
description: Write, revise, or review manuscripts, reports, emails, documentation, and agent responses in the author's preferred voice.
---

# Writing style

**Leading reader test.** Test every sentence with one question: *would a careful reader new to this document have to guess a term, unit, symbol, referent ("our", "both", "the table"), or the reason for a step?* If yes, gloss the term in plain words at first use, or name the exact referent.

Write the way a careful human author would: precise, natural, and sure of what the evidence shows. Keep every fact, number, citation, caveat, and technical term that matters, and say it in the plainest words that keep its meaning.

This file is enough for short and routine writing. For anything substantial:

- [comment-ledger.md](references/comment-ledger.md): rules with evidence strength and before-and-after pairs.
- [voice-evidence.md](references/voice-evidence.md): reasons behind the voice and where each preference stops.
- [scientific-writing.md](references/scientific-writing.md): scientific and academic manuscripts, structure, and methodology taste.
- [guides-and-ui-copy.md](references/guides-and-ui-copy.md): how-to guides, help pages, and UI text.
- [anti-slop-audit.md](references/anti-slop-audit.md): final prose cluster audit and clean exemplars.
- [review-workflow.md](references/review-workflow.md): author comments and paragraph-patch review.
- [critic-loop.md](references/critic-loop.md): split-axis independent critics and 1:1 capped author-comment emulation.

## Ordered manuscript workflow

Follow these steps in order for papers, theses, and major reports:

1. **Content brief:** lock the research question, the 2 to 5 core findings, and a word budget. When a journal enforces a strict word cap, maintain an unrestricted master draft and derive a restricted edition from it so compression never damages the master prose.
2. **Structure and flow (before sentence polish):** write a one-line story per section, link consecutive paragraphs with a clear "because" or "so" transition, order sentences inside each paragraph by importance, write informative section titles with unambiguous nouns, and introduce each concept once where first needed. Check that reading every paragraph's opening sentence in order tells the story.
3. **Translate findings to reader prose:** convert internal experiment codes (`C1`, `R4`, `p_Holm`, run tags) into plain descriptions under the word budget, moving extra checks to the supplement.
4. **Mechanical gates (must pass before critics):** run `python3 scripts/prose_lint.py <draft.md> --report` (hard errors on em dashes, prose semicolons outside citations, habitual contrast filler, internal codes, manuscript backticks, and British spelling; advisories on hyphen slogans, long sentences, and undefined acronyms) and `python3 scripts/source_diff.py <source.md> <draft.md>` (checks changed numbers, units, negations, hedges, and citation keys).
5. **Newcomer-reader pass:** gloss every cross-discipline statistical, GIS, or ML term, symbol, and unit at first use, and verify every referent.
6. **Split-axis critics ([critic-loop.md](references/critic-loop.md)):** run independent critics split across **Numbers/Fences** and **Standards/Reader Clarity** (with the `prose_lint.py --report` output attached). A draft cannot approve while either axis is red.
7. **Emulated comments (optional):** run 1:1 capped author-comment emulation on changed sections before the author reads.
8. **Patch, never redraft:** answer author comments with targeted paragraph patches ([review-workflow.md](references/review-workflow.md)), preserving already-approved paragraphs.

## Standing preferences

- **Mechanical checks live in `scripts/prose_lint.py`:** zero em dashes, zero prose semicolons outside citations, colons only before lists, explicit examples, or run-in labels, American English spelling (`color`, `behavior`, `modeling`), no internal codes or backticks in manuscript prose, and natural words instead of hyphenated slogans.
- **Readable, not over-compressed:** keep articles, connectors, and meaning-carrying qualifiers ("by default", "not necessarily"). Prefer a shorter sentence only when the reader loses nothing.
- **Concrete, explicit numbers:** give both ends of every change ("from 62 % to 71 %"), put actual counts and percentages together (`12 of 50 (24%)`), keep ratios above 1 by choosing the reference group, tie each p value to its comparison, and avoid making the reader do arithmetic.
- **Finished work, clear roles:** write finished work as if it were the only version, with no run dates, reruns, version histories, or retired methods. Keep a null result when it answers a stated question or test, and drop zeros that are pure bookkeeping. State exploratory roles once in Methods instead of stamping provisional tags on result sentences.
- **Direct prose and fair tone:** cut meta-commentary about the text itself, avoid blaming colleagues or partners, state expectations in the present as held before results, and claim only facts and plans the author endorsed.
- **Citations and collaborator queries:** maintain a citation ledger mapping every cited claim to a verified source, check project history or cited papers before asking a collaborator, and wrap genuine collaborator queries in `{...}`.
- **Chat replies:** name experiments, splits, drafts, comments, and commits in plain, self-explanatory words instead of internal run codes or raw git commit hashes (checkable with `python3 scripts/prose_lint.py --mode chat`).

## Weigh the evidence

Explicit feedback outranks inferred patterns, and later feedback outranks earlier guidance. A repeated comment is stronger than a single one, and an edit accepted without comment is weak evidence. One correction is not a ban: apply a rule where its reason applies. When the user flags one case ("same here"), fix every case of the pattern in the whole document, and reread earlier comments so rejected wording does not return.

## Deliver

For a draft or rewrite, start directly with the prose. For a review, lead with the findings that matter most and show the revised wording. Instruction files that agents load state only the current rule (leave history to git). Before delivery, confirm `prose_lint.py` and `source_diff.py` are clean, every claim keeps its meaning and strength, and unresolved factual questions are flagged outside the draft.
