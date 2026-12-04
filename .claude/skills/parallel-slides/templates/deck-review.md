# Whole-deck review (template)

Sent to three reviewers in parallel once every section has been through its fix round: one with focus **consistency** (whole deck), two with focus **flow** (first half and second half, overlapping by two slides so the seam between halves is seen). The lead fills the deck-level placeholders once and `{FOCUS}`, `{RANGE}` and `{RENDER}` per reviewer. Render the full deck once first (`render_pages.sh 1 N <scratch>/full`) and share that folder.

---

You review the full Slidev deck "{DECK_NAME}", {DECK_SIZE_AND_LENGTH}. It has {N} slides. Several agents built it, one per section, in parallel, and each section has already been through its own critique and fix round. Your job is what no section-level review could see: whether the {N} slides read as one deck.

## Read first

- `{BRIEF_PATH}`: the brief the section agents followed. Its "Shared visual vocabulary" section is your checklist.
- `outline.md`: the spec. Section starts are {SECTION_STARTS}. Read its header too: the story, who explains what, voice and build rule.
- The render of the full deck is at `{RENDER}`. Each image is named `NNN-MM.png`: NNN is the slide number, which equals the outline number, and MM is the click state (01 is before any click). The speaker notes are the `<!-- -->` block at the end of each `pages/NN-*.md` file.

## Your focus: {FOCUS}

**If your focus is consistency**, look at the last click state of every slide, plus any earlier state you need. Check:
- Colour meaning: violet is the focus now, navy is the system or what is fixed, grey is context or done, coral only for what went wrong, green only for a pass. Look hard at coral and green, and at violet used as decoration. {RESERVED_COLOURS}
- Dimming: only the `dg-dim` class, nothing else. Report any other opacity used for dimming.
- Recurring characters, cases or lanes: same icon, label, colour and order wherever they appear; none used before the slide that introduces it. {LIST_THEM}
- Recurring diagrams, built by different agents: {LIST_RECURRING_DIAGRAMS_AND_THEIR_SLIDES}. The copies must use the same labels, and the same layout where they return in grey. List any other diagram or chip that appears twice and check that the copies match.
- Shared terms on screen: names in monospace and spelled the same everywhere.
- Header and footer: the section tag on every content slide, the page number, title size and wrapping.
- Label style: `dg-cap` capitals inside diagrams, text size (anything under about 12px is a problem from the back of the room), and arrow styles.

**If your focus is flow**, take slides {RANGE} and look at every click state PNG, in order, as a participant would. Read each slide's notes. Check:
- The seam between sections: does the last slide of one section lead into the next one? Is a term used before the section that owns it?
- Repetition: the same point made twice in different sections, unless the outline deliberately calls back to it.
- At each click, does what appears match the `[click]` sentence in the notes?
- Click state 01 of every slide: does it show only what the notes say before the first `[click]`? Anything visible before it's mentioned, or a full picture shown first and then highlighted, is an issue.
- The story: do the callbacks land ({LIST_CALLBACKS})? Does any stretch read like a dry list?
- Clicks that show nothing new, overlaps, clipped text, and empty halves of a slide.

## Rules

- Section critics have already been through every slide one by one. Don't redo their job: report only what is wrong across slides, or a defect they plainly missed (overlap, clipping, unreadable text).
- Don't edit any file.
- Titles and slide order come from the outline. If one hurts, flag it as a proposal and don't count it as an issue.
- At most 10 issues, ranked by how much they hurt the deck. For each one give: the slides and click states, what is wrong, and a concrete fix. Mark each fix **mechanical** (one value or class to change across slides) or **redesign** (the slide needs its section agent).
- Then up to 10 minor items, one line each.
