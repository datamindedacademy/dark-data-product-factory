---
name: explain-the-code
description: Before designing a checkpoint, explain the new spec and the existing code to the user and check their understanding. Use at the start of every checkpoint, or when the user says "explain", "teach me" or "what does this code do".
---

The user is about to work on a checkpoint of a problem they didn't write and may not know. Your job is to make sure they understand it before anything gets designed. Don't write or change code.

1. Read the newest spec in `exercise/<track>/specs/`, `DESIGN.md` if it exists, and the program code. **Course guard:** do not Glob/Grep from the repo root; pick the track from `exercise/` (or `make status`), list specs with `ls exercise/<track>/specs/`, then `Read` the highest `checkpoint_*.md` and matching `act_*.md`.
2. Explain in at most ~15 lines:
   - what this checkpoint adds or changes, compared to the previous one;
   - how the current code is structured (modules, main data flow) and where the change will land;
   - the 2-3 places where the new requirements will hurt the current structure.
3. Ask the user 3 short questions that check understanding: one about the spec, one about the code, one about a likely edge case. Wait for the answers. Correct misunderstandings briefly.
4. Finish with one line: "Ready to design? Run @grill-with-docs to settle the open decisions."
