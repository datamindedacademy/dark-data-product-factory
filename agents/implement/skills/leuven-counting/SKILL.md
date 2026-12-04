---
name: leuven-counting
description: City counting rules from specs. Use for Telraam, parking, gewone werkdag, koten, or citizen-reports in input/spec.json.
---

# Leuven counting (workspace copy)

Canonical rules are in `specs/` (telraam.md, calendars.md, parking.md, citizen-reports.md, student-rooms.md).
Query patterns are in `sql/` (runnable DuckDB, mirrors counting rules) — load tables in
`output/analysis.py`, adapt queries from `sql/`, validate with `run_sql` before you finish.

## Workflow (every request)

1. Read the relevant spec files and `input/spec.json`.
2. Use **telraam_local_time** / **gewone_werkdag_sql** / **public_holidays_2025_sql** when building SQL.
3. Prototype with **run_sql**, then copy working logic into **output/analysis.py**, run with **shell**.
4. Write **output/answers.json** to match the issue Answers template.
5. **check_answers()** — if OK, stop.

## Fietsers (Telraam)

See `sql/fietsers.sql`. Brusselsestraat Q1/Q3: hours 7–18, 12 hours/day, uptime ≥ 0.5, gewone werkdag
2025, join `weer` for Q3 dry/rain. Q2: bike share per straat for all 2025 hours with uptime filter.

## Parkeren

See `sql/parkeren.sql`. Occupancy from vrije_plaatsen and capaciteit; **full** means ≥ 95%.
Apply stale-feed rule (drop long unchanged vrije_plaatsen streaks).

## Buurten

See `sql/buurten.sql`. Add eligible koten to Statbel TOTAL per sector.

## Meldingen

See `sql/meldingen.sql` and **crew_working_day_hint()**. Exclude wijkploeg. Dedup rule applies to Q2
verlichting only; Q1 zwerfvuil count is raw resident reports.

Telraam **night** counts are separate from bikes/cars — do not treat an afternoon drop as fewer cyclists
(specs/telraam.md). Never scale counts manually for uptime.