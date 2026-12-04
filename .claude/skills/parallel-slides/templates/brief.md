# Builder brief (template)

The lead copies this file to the scratchpad as `brief.md`, fills every `{UPPERCASE}` placeholder that is the same for all builders, and deletes the bracketed hints. `{SECTION}`, `{FIRST}`, `{LAST}` and `{SCRATCH}` stay as they are: each builder's spawn prompt gives them.

---

You build the slides for the section **{SECTION}** (outline slides {FIRST} to {LAST}) of the Slidev deck "{DECK_NAME}", {DECK_SIZE_AND_LENGTH} for {AUDIENCE}. Other agents build the other sections in parallel, at the same time, so consistency comes only from following this brief exactly.

Work in `{DECK_ROOT}` (run every command from there). The academy-slides skill lives at `SKILL={ACADEMY_SLIDES_SKILL_DIR}`.

## Read first

- `outline.md`: the whole header ({HEADER_PARTS_TO_READ, e.g. story, recurring visuals, measured or story, voice, build rule}), then your slides. Title, Narrative and Visual are the spec. The narrative is what the speaker says; the slide supports it. Skim the titles of the other sections so you know what comes before and after.
- {SHARED_COMPONENTS, e.g. `components/Lane.vue`, `components/LaneMap.vue`}: shared components for {WHAT_THEY_DRAW}. **Always use them** for those things; never redraw them. Read their props in the files. Drive them by clicks with `$clicks` plus `clicks: N` in the frontmatter.
- `{PATTERNS_FILE}`: reference slides with the same theme (a diagram that builds up, a known diagram with new elements on top, separate points that appear and dim, numbers). Copy their markup, not their content.
- `$SKILL/SKILL.md` (layouts, components), `$SKILL/references/component-tour.md`, `$SKILL/references/voice.md`.
- `style.css` in the deck root: deck-level classes to reuse ({LIST_THE_CLASSES}).
- {REAL_MATERIAL: earlier decks, branches, runs or logs to take real excerpts from, with the exact `git show` or path. Delete this bullet if there is none.} Excerpts are trimmed, never rewritten: no invented code, numbers or messages.

## The story and the voice

- **One sentence carries the day:** {STORY_SENTENCE}
- {RECURRING_CHARACTERS_OR_CASES: names, icons, colours, fixed order. Delete if none.}
- **Measured or story.** Never present an anecdote, a quote or a single run as a result. A caveat (one run, vendor claim, agent review only) sits on the slide where the claim is made, not slides later.
- **Titles** are the outline's Title, word for word. At most one `<span class="dm-accent">` per title, on the key word, and only if it helps.
- **The speaker explains, the slide shows.** Comparisons, caveats and explanations live in the notes, not on the slide.
- **No em dashes** anywhere (use a colon, comma or full stop). No hype words. Bold sparingly.

## The style: minimal, one focus at a time

1. **One idea per slide.** The title states it, the body shows one visual that proves or explains it.
2. **Word budget.** At most 20 words on the slide besides the title. Labels inside a diagram and real code or output excerpts don't count, but keep them short. A table or comparison may go up to 35. If the Visual needs more, simplify and report it.
3. **Visual over text.** A diagram, flow, number, code panel or image beats bullets. Never more than 4 bullets.
4. **Things appear when they are mentioned, not before.** Most important rule. Click state 01 (before any click) shows the title and only what the narrative mentions before its first `[click]`. Every other element appears at the click whose sentence mentions it, in that order. Never show the whole picture first and highlight parts later. Exception: a visual the audience has already seen may return in grey as context, with only the new elements appearing. At most 5 clicks per slide. Narrative cues like `[pause]` are not clicks.
5. **Dim what is done.** Separate points: earlier ones turn grey with `dg-dim` once the next appears. Parts of one picture stay. A `v-mark` on a key word or number, at the click where it's said, is fine.
6. **Motion only to show change.** No decorative fly-ins.
7. **Speaker notes.** Put the outline's Narrative in the notes (`<!-- ... -->`), word for word, with each `[click]` marker at the start of its sentence. The number of `[click]` markers equals the number of clicks. Add the outline's TODO lines as `TODO:` and every `[verify]` item as `VERIFY:`. Strip `[verify]` from on-slide text.

## Shared visual vocabulary

- **Colour has a meaning.** Violet (`dm-accent`, #543edc) = what to look at now. Navy = the system, things fixed or enforced. Grey = context, done, less important. Coral (`--dm-coral`) only for what went wrong. Green (`--dm-green`) only for a pass tick. {RESERVED_COLOURS, e.g. per-character or per-lane colours, or delete.}
- **Code and real output** go in a `.panel` with a `.panel-h` bar naming the file or command, and a language-tagged code block.
- **Pass and fail:** `i-ph-check-bold` green, `i-ph-x-bold` coral.
- **Numbers:** `Stat` or a large figure, at most two per slide.
- **Labels inside SVG diagrams** use `dg-cap` in capitals.
- **Icons:** Phosphor `i-ph-*-bold`, written literally.

## Technical notes (each one cost a render before)

- Arrow marker ids must be unique per slide: `arr-NN` with the outline number.
- Never put `:class` on the same element as `v-click`. Wrap one in the other.
- Several elements that must appear together at one click: give each `v-click="N"` with the same N. Plain `v-click` on each makes one click per element.
- If clicks are driven only by `$clicks` (no `v-click` on the slide), set `clicks: N` in the frontmatter.
- Don't use `v-switch` next to `v-click`.
- SVG text doesn't wrap. Keep labels short or split them.
- `source:` is a single-quoted HTML string; double any `'` inside.
- Section dividers use `layout: section`; statements `layout: statement`; cover `layout: cover`; the last slide `layout: thanks` or `end` as the outline says.

## Output

- Write one file per slide at the `src:` path that `slides.md` gives for its `outline:` number. Each file starts with frontmatter (`layout`, `outline: NN`, `tag:` set to the outline's Section on content slides, and `source:` with the 1 to 3 strongest Linked content items as links) and has the outline's Title as its `# ` heading.
- Touch nothing else: not `slides.md`, `outline.md`, `components/`, `style.css`, the theme or other agents' pages. If a shared component is missing something you need, report it instead of changing it.
- Before reporting, render: `$SKILL/scripts/render_pages.sh {FIRST} {LAST} {SCRATCH}` and look at every PNG (one per click state). Check click state 01 of every slide against rule 4 first. Fix overflow into the source line or the page number, overlaps, clicks in the wrong order, and Vue warnings.
- Reply with: the files you wrote, every departure from the outline's Visual and why, which real excerpts you used, and anything you couldn't do. Keep it short.

## Fix round

After you report, a critic looks at your rendered slides as a participant would, without seeing the outline. You'll get its critique. Handle every issue, minor ones included: fix it, or reject it in one line saying why (it goes against the outline, or breaks a rule in this brief). The outline still wins: no new slides, topics or claims. Render again, look at every click state PNG, and reply with one line per issue: fixed or rejected, and why.
