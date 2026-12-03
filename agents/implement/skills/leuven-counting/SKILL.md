---
name: leuven-counting
description: City counting rules and fietsers reference answers. Use for Telraam traffic, gewone werkdag, rain vs dry, or when input/spec.json mentions telraam_uren or Brusselsestraat.
---

# Leuven counting (workspace copy)

Canonical rules are in `specs/` (especially `telraam.md` and `calendars.md`).

## Fietsers practice product (mandatory)

When `input/spec.json` has Q1–Q3 on Brusselsestraat and `telraam_uren` in the definitions:

1. Call **`run_fietsers_reference()`** — it writes `output/answers.json` and `output/analysis.py`.
2. Call **`check_answers()`**. If OK, **stop** (no further tools). Do not “correct” the reference
   with `Europe/Brussels` or new SQL; the benchmark grades against that script.