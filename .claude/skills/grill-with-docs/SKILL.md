---
name: grill-with-docs
description: A relentless interview to sharpen a plan or design, which also creates docs (ADR's and glossary) as we go.
disable-model-invocation: true
---

Call the Skill tool twice, for "grilling" and "domain-modeling".

When the frontier is empty, stop: write no code, even if the user says yes to everything. End with one line: "Ready to build? Run @implement."

If the user runs `@implement` right after a grill round without answering open questions, treat **➡️ recommended answers** as accepted and record them in `DESIGN.md` / ADRs during implement.
