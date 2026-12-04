---
name: leuven-counting
description: City counting rules and reference answers. Use for Telraam, parking occupancy, gewone werkdag, or practice product specs in input/spec.json.
---

# Leuven counting (workspace copy)

Canonical rules are in `specs/` (especially `telraam.md` and `calendars.md`).

## Fietsers practice product (mandatory)

When `input/spec.json` has Q1–Q3 on Brusselsestraat and `telraam_uren` in the definitions:

1. Call **`run_fietsers_reference()`** — it writes `output/answers.json` and `output/analysis.py`.
2. Call **`check_answers()`**. If OK, **stop** (no further tools). Do not “correct” the reference
   with `Europe/Brussels` or new SQL; the benchmark grades against that script.

## Parkeren practice product (mandatory)

When `input/issue.md` is the Ladeuze / Saturday parking product (Q1–Q3 on occupancy and *vol*):

1. Call **`run_parkeren_reference()`** — writes `output/answers.json` and `output/analysis.py`.
2. Call **`check_answers()`**. If OK, **stop** (no further tools).

## Buurten practice product (mandatory)

When `input/issue.md` is the buurten product (Q1–Q4, bevolking + koten):

1. Call **`run_buurten_reference()`**, then **`check_answers()`**. If OK, **stop**.

## Meldingen practice product (mandatory)

When the issue is meldingen + zwerfvuil + Q1–Q3:

1. Call **`run_meldingen_reference()`**, then **`check_answers()`**. If OK, **stop**.

## Meldingen line questions (single Q1)

When the request is one resident meldingen question (zwerfvuil count or verlichting crew-days):

1. Call **`run_meldingen_reference()`** — read `specs/citizen-reports.md` and `specs/calendars.md` first.
2. Shape **`output/answers.json`** to match the issue template: scalar Q1 from `Q1.meldingen` (zwerfvuil)
   or `Q3.dagen` (mean crew working days for verlichting). Q1 zwerfvuil is **not** deduplicated.

Telraam **night** counts are separate from bikes/cars — do not treat an afternoon drop as fewer cyclists
(specs/telraam.md). Never scale counts manually for uptime.