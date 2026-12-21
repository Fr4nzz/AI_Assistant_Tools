# Independent critics and author-comment emulation

For substantial writing such as a thesis chapter, paper, progress report, or high-stakes email, get independent reviews before delivering the draft.

## Independent critics via `sol-loop`

Follow the `sol-loop` skill and your local model-pairing settings instead of hardcoding model names here. Pair two independent reviewers from different model families so the pair catches mistakes a single family misses.

### Split critics by axis (required for manuscripts)

Do not combine factual auditing and prose quality into one rubric where passing numbers mask unreadable prose:

- **Axis 1 (Numbers, fences, and science):** checks arithmetic, denominators, statistical fences, citations, scope conditions, and contribution.
- **Axis 2 (Standards and reader clarity):** receives the output of `python3 scripts/prose_lint.py <draft.md> --report`, the newcomer-reader test, and [comment-ledger.md](comment-ledger.md), and grades readability, flow, glossary coverage, and voice independently.

Report both axes separately. A manuscript cannot reach `APPROVE` while either axis is red.

Include these items in every critic brief:

- The intended audience, genre, purpose, and target venue.
- `Not required:` what the document does not need (for example extra caveats, a longer methods paragraph, or an expanded limitations section) so critics do not ask for defensive bloat.
- The relevant skill files (`SKILL.md`, the matching genre reference, and `prose_lint.py --report` output; attach [comment-ledger.md](comment-ledger.md) to the Standards critic).
- Earlier author decisions on the same document so critics do not reopen settled scope or tone choices.
- The comment list and decision table when revising a commented draft, asking critics to verify every item.

Fix each blocker and should finding with the smallest accurate edit, or decline with concrete evidence. A finding without a quoted sentence it would mislead is a nit. Do not add hedges, caveats, or qualifiers just to appease a critic unless the claim is wrong or unsupported. The author's direct decisions on scope and tone always outrank critic suggestions.

## Two-family author-comment emulation

Use this workflow to predict comments the author would leave on changed sections before sending a draft:

1. **Ground the reviewers.** Provide the relevant skill guides, existing author decisions, and the changed sections (plus figures and tables). Keep unrelated private records local.
2. **Run two independent extrapolators in parallel.** Launch two reviewers from different model families blind to each other. Focus on the categories the author actually raises (comprehension and glossary, paragraph flow, missing numbers, citations, and design questions) and cap synthetic comments at roughly **1:1** with the author's real comment density.
3. **Keep every comment focused and single-ask.** Write one ask per comment, concise at roughly 15 to 35 words, mostly phrased as a question, anchored to an exact verbatim quote, with zero exclamation marks and zero em dashes. Flag any fact or decision only the author can supply.
4. **Critique and merge within budget.** Run `sol-loop` critics on both proposed comment sets against author decisions and this skill to drop false alarms, unbundle multi-ask comments, and verify anchors. Merge surviving items into one deduplicated list and run further passes strictly within the `sol-loop` round budget. Report any blocker still open after that budget as stuck, with both sides, for the author to decide.
5. **Deliver inline comments or targeted patches for approval.** Present merged comments with verbatim anchors and wait for author approval before rewriting prose.

Emulated comments are predictions, not author judgments. Label them clearly as emulated, keep them separate from real feedback, and never record them in the comment archive or ledger as evidence.
