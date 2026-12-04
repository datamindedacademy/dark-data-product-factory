---
name: feynman-review
description: Review a teaching story end to end through Feynman's lenses on explanation (name vs thing, concrete before abstract, no leaps, honest limits) and produce a concept ledger of every term with where it is first used and first explained. Works on a plan or outline before slides exist, or on a built Slidev deck. Use when the user asks for an end-to-end story review, suspects concepts are introduced without explanation, or wants a deck checked before it is presented.
---

# Feynman review

A fresh agent reads the story the way the audience meets it and tries to retell every idea in plain words. Where it can't, something was named but not explained, arrived before its reason, or skipped a step. The lead (you) then verifies the findings and fixes the ones that hold.

Use it twice in a deck's life: on the **plan** (story plan or outline) before any slide is built, where fixes are cheap, and on the **deck** at the end, where it catches what section-level critics can't see because each saw only part of the story.

## 1. Run the review

Spawn one fresh agent with `prompt.md` filled in. Don't give it your own list of suspected problems: a reviewer handed a hypothesis tends to return it confirmed. Give it the audience instead, as concretely as you can, including which terms are new to them.

On a built deck, the reviewer reads only the speaker notes and the slides, never the outline: it must judge what reaches the room, not what was intended.

## 2. Verify before fixing

Read the report, then check every top issue and every "late" or "never" row of the ledger against the actual pages (or plan). Sort them into confirmed, plausible and rejected, and say why for each rejection. Reviewers are often half right: the term really is unexplained, but the fix they propose belongs on a different slide.

Present the verified list to the user with your recommendation, and agree on any rule that comes out of it (for example "every new term gets a plain-words clause the first time it is said") before editing.

## 3. Fix

- **Outline first, then pages.** Every fix goes into the outline block (Narrative, Visual, Title), then into the page, so the next rebuild keeps it.
- **Prefer the smallest fix that makes the listener able to retell it:** a plain-words clause after the term, an everyday comparison, a reference point for a number, a caveat moved to the moment the claim is made. New slides only when nothing else works.
- **Scripted edits:** back up `outline.md` and `pages/` to the scratchpad first. Write the replacements as (file, old, new) pairs and assert every old string is found before writing anything. Outline and page wording can differ slightly, so check both.
- **After any renumbering**, grep for "slide NN" references in the outline and the notes.
- Re-run `check_sync.py`, re-render the changed slides and look at every click state.

## 4. Report

Tell the user which issues you fixed (one line each, with the slide), which you rejected and why, and which stay open because they need the user's decision.
