---
name: parallel-slides
description: Build or rebuild a Slidev teaching deck from its outline with one builder agent per section running in parallel, a participant-eyes critic per section, a fix round, and a whole-deck review for consistency and flow. Use when a deck has 20+ slides, the outline is ready, and the user wants the slides built fast without them drifting apart. Builds on the academy-slides skill (outline format, render and sync scripts).
---

# Parallel slides: build, critique, fix, review

One agent per section builds the slides in parallel. A critic who never sees the outline looks at the renders as a participant would. The same builder fixes what the critic found. Then three reviewers check the whole deck for what no section could see. The lead (you) prepares the inputs, runs the loop and applies the last fixes.

Consistency across parallel agents comes from only two places: **the outline** and **the shared brief**. Everything this skill asks of the lead before the fan-out exists to make those two complete.

Requires the `academy-slides` skill: its outline format, `scripts/render_pages.sh FIRST LAST OUTDIR` (one PNG per click state, named `NNN-MM.png`) and `scripts/check_sync.py`. Set `SKILL=<path to academy-slides>`.

## 1. Before the fan-out (lead, sequential)

Do not spawn builders until all of this exists. Every gap here turns into six different answers later.

1. **The outline is final for this round.** Every slide block has Section, Title, Narrative with `[click]` markers, Visual and Linked content. The Visual names what appears at each click, in the order the Narrative mentions it. The header states: the one sentence the deck carries, recurring characters or cases (name, icon, colour, order), recurring diagrams and the slides where they return, who explains which term first, measured vs story, voice. `check_sync.py` prints `In sync`.
2. **`slides.md` already lists every page** (`src: ./pages/NN-slug.md` plus `outline: NN`), so builders never touch it.
3. **Shared components for anything drawn on more than one slide** (a map, a set of lanes or characters, a checklist), written and rendered by you, with their props documented in a comment at the top. Builders must use them, never redraw them. This is what keeps a recurring picture identical across sections.
4. **Deck-level CSS classes** in `style.css` for repeated building blocks (cards, panels, chat messages, comparison rows, callouts, grids).
5. **A patterns file**: three or four finished slides from a deck with the same theme (a diagram that builds up click by click, a known diagram returning in grey with new parts on top, separate points that appear and dim, a big number). Builders copy markup from it, not content.
6. **The brief**: copy `templates/brief.md` to the scratchpad, fill every deck-level placeholder, delete the hints. Read it once as a builder would: anything a builder would have to guess, write down.
7. **Split into sections** of 6 to 13 slides along the outline's own sections. Each builder owns a disjoint slide range and only the page files in it.

## 2. Build (parallel)

Spawn one builder per section in a single message so they run at the same time. The spawn prompt is short:

> Work in `<deck root>`. Read `<scratch>/brief.md` and follow it as your brief with SECTION = ..., FIRST = ..., LAST = ..., SCRATCH = `<scratch>/b-FIRST-LAST`. Stay available after you report: a critic will review your renders and you'll get a fix round.

Keep each builder's name or id: the fix round goes back to the same agent (SendMessage), because it already knows its slides.

## 3. Critique and fix (per section, as each builder reports)

Don't wait for all builders. When one reports:

1. Skim its departures from the outline. Accept or correct them now.
2. Spawn a critic from `templates/critic.md` with that section's range and a `{BEFORE}` paragraph: what the audience has heard before this section and which terms are already explained. The critic reads only the renders and the speaker notes, never the outline: it judges what reaches the room, not what was intended.
3. Forward the critique verbatim to the same builder. It fixes or rejects every item in one line each, re-renders and reports.
4. Look at the new renders yourself, at least click state 01 of every slide and the last state.

## 4. Whole-deck review (after every section is fixed)

1. `check_sync.py` must print `In sync`. Render the full deck once to `<scratch>/full`.
2. Spawn three reviewers in parallel from `templates/deck-review.md`: **consistency** over the whole deck, and **flow** over the first half and the second half, with the halves overlapping by two slides.
3. Apply the **mechanical** fixes yourself (a class, a label, a colour across slides). Send each **redesign** to the builder that owns the slide, or do it yourself if the builder is gone.
4. Re-render the slides you changed and look at them.

## 5. Story review

Finish with the `feynman-review` skill over the whole deck: it catches terms used before they are explained, which section critics and flow reviewers miss because each sees only part of the story.

## Lessons that cost a round

- **Outline first, always.** A change asked for on a slide goes into the outline block first, then the page. Otherwise the next round rebuilds the old version.
- **Critics must not see the outline.** A critic who knows the intent reads it into the slide.
- **Cap the findings** (5 per section, 10 for the deck) and say "nothing to fix is valid". Uncapped reviewers fill quotas with noise.
- **Check click state 01 first.** "Everything visible before it's said" is the most common defect by far.
- **Verify before you fix.** Reviewers are confident and sometimes wrong. Check each finding against the page before acting on it, and say which ones you rejected.
- **Back up before scripted edits** (`cp -r pages <scratch>/pages.before-X`), and make replacement scripts assert that every old string is found before writing anything.
- **After inserting or removing a slide**, grep the outline and pages for "slide NN" references: renumbering silently breaks them.
- **Never invent real output.** Code, logs, numbers and messages shown as real are trimmed excerpts from the real source, named in `source:`.
