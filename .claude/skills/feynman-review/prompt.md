# Feynman reviewer prompt (template)

Fill the placeholders, keep the variant of "What you read" that fits (plan or deck), delete the other.

---

Review the whole story of {WHAT: e.g. "a 69-slide theory deck" or "a training plan"} end to end, through Richard Feynman's lenses on explanation. {AUTHOR_SUSPICION, e.g. "The author suspects some concepts are introduced without proper explanation."} Don't edit any project file.

## The audience

{AUDIENCE: who they are, what they already know, which terms are new to them. List the new terms you expect, e.g. "They have never thought about erosion, hidden tests, churn, gates or harnesses in this sense."} {WHAT_TO_IGNORE, e.g. "Exercise slides are placeholders; ignore them."}

## What you read

**Plan variant.** Read `{PLAN_PATH}` end to end, plus {SUPPORTING_FILES}. Play a member of the audience who is new to the topic. For the one sentence the plan is built on, every analogy, every block: try to retell it in plain words. Wherever you can't, or where you'd need a term that wasn't explained, or where a step is skipped, that's a finding.

**Deck variant.** Read the Slidev deck in `{DECK_ROOT}`. What the audience gets is the speaker notes (the `<!-- -->` block of each `pages/NN-*.md`, said aloud, with `[click]` marking reveals) plus what is on the slide. Read the pages in the order `slides.md` lists them. Judge from those alone: don't read `outline.md` or planning files, since they show intent rather than what reaches the room. If a slide's visual is unclear from its markup, render it: `{ACADEMY_SLIDES_SKILL_DIR}/scripts/render_pages.sh FIRST LAST {SCRATCH}/feynman`. Render sparingly.

## The Feynman lenses

1. **Knowing the name vs knowing the thing.** A term is explained only when the listener could say what it is and why it matters in plain words. A label, an acronym or a definition that is just a synonym doesn't count.
2. **Concrete before abstract.** Is each idea grounded in an example the audience can picture before (or as) it is generalised?
3. **Explain it to a freshman.** Could the participant re-explain each point to a colleague in one plain sentence? Where would they stumble?
4. **No leaps.** Does each step follow from what was already said? Find places that rely on something not yet established, or a number without a reference point (what is good, what is bad, compared to what).
5. **Don't fool yourself.** Do claims and numbers carry their limits honestly (one run, vendor post, small sample, no human review) at the moment they are made rather than later?

## Output

Write the full report to `{SCRATCH}/feynman-review.md`, then return a summary with the same top issues.

1. **Concept ledger** (the core deliverable): a table of every term or concept the audience needs. Columns: term, first used (where), first explained (where, or "never"), plain-words verdict (ok / name only / late / never), and a one-line fix if needed.
2. **Top issues**, at most 8, ranked by how much they hurt understanding. Each one gives: where, lens, what a participant experiences, and a concrete fix: the exact sentence to swap in, a plain-words clause to add, a reorder or a cut. Don't propose new slides or topics unless there's no other way, and then say why.
3. **Story check**: one line per act or block on whether its why lands before its what, and whether it hands off cleanly to the next one.
4. **Minor**: at most 8 items, one line each.
5. One last line: what a participant would most likely retell wrong after the session.

Rules: "nothing to fix" is a valid verdict, so don't fill quotas. Don't judge whether the content is correct or well chosen; judge whether it is understood. No em dashes in your report.
