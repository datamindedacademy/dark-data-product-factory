---
name: fresh-review
description: Review a finished checkpoint in a fresh context that didn't write the code. Use after implementing a checkpoint and before running `make score`.
---

A review only helps if the reviewer doesn't share the author's assumptions. Don't review in the session that wrote the code.

- **Preferred**: hand the review to the `reviewer` subagent (OpenCode: `@reviewer`; Claude Code: the `reviewer` agent). Give it only the track and checkpoint number, not your reasoning.
- **Otherwise**: open a new session and say: "Review checkpoint N of exercise/<track> as the reviewer."

The reviewer checks the code against the spec and `DESIGN.md`:
- spec mismatches, missed edge cases and error paths;
- structure that will be hard to extend at the next checkpoint;
- duplication and untested behaviour.

It writes `exercise/<track>/REVIEW.md`, most severe finding first, and changes no code.

Then, back in the working session: fix the findings that are real, note the ones you reject and why, keep `uvx pytest tests -q` green, and delete REVIEW.md.
