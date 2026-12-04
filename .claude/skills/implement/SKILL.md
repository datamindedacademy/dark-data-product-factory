---
name: implement
description: "Implement a piece of work based on a spec or set of tickets."
disable-model-invocation: true
---

Implement the work described by the user in the spec or tickets.

If the user passes a ticket reference, fetch it from the issue tracker and state its title before starting. If the reference is ambiguous, ask.

Write the tests together with the code, at pre-agreed seams. (Changed for this course: the original calls the `tdd` skill, which this repo leaves out.)

Run single test files regularly, and `make check` (lint and the full test suite) once at the end.

Once `make check` is green, review the work with the `code-review` skill.

- For local, uncommitted work, follow **code-review** §1b (include untracked paths) before any review sub-agents see the diff.
- Do **not** pass a `model` argument to review sub-agents unless the user named a slug in this session.
- If sub-agent spawn fails, run **code-review** yourself in this session (both Standards and Spec axes, same headings).

Run `make check` again if review drives further edits.

## Finish and commit

**Commit** only when the user's rules for this session explicitly allow it (for example they asked you to commit). If unclear, stop with `git status` and a suggested message — do not commit.

When commit is allowed:

1. Run `git status`, `git diff`, and `git log -3 --oneline` (parallel).
2. Stage the feature paths; commit with a short message focused on why.
3. If commit fails because `user.name` / `user.email` is unset: report the failure and tell the user to configure identity locally. **Do not** run `git config`.
