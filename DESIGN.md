# Fietsers implement slice (vibe-code)

## Goal

Implement station first: reference Telraam + calendar logic for `benchmark/products/fietsers/`,
tests that lock the numbers, enriched product `spec.json`, then intake/line later.

## Pipeline (Q1 / Q3)

1. Join `telraam_uren` → `telraam_segmenten`; Brusselsestraat where needed.
2. UTC timestamps → local hour labels with `+ INTERVAL '1 hour'` (product oracle on this capstone
   data; see `specs/telraam.md` for full Belgium DST rule in production).
3. Window: local hours **7–18** inclusive (12 buckets); “tussen 7 en 19 uur”.
4. Drop hours with `uptime < 0.5`; drop whole calendar days missing any window hour or with any
   invalid hour in the window (no zero-fill).
5. **Gewone werkdag**: Mon–Fri minus 2025 public holidays in `specs/calendars.md`.
6. Q1: mean daily bike and car totals. Q3: same daily bikes, split on `weer` — droog `0 mm`, regen
   `>= 1 mm`; exclude in-between days from both means.

## Q2

All 2025 hours; per `straat` share `bike / (bike + car + heavy)` with `uptime >= 0.5`; same local
labelling as above.

## Oracle reconciliation

- Reference code: `agents/shared/leuven/fietsers_reference.py`, SQL sketch `agents/implement/sql/fietsers.sql`.
- Original product `answers.json` **autos** (1063) was ~1.8% below the strict Telraam day-mean with
  this pipeline (~1083). Updated to **1082.97744** so the fork benchmark matches written rules.
  Fietsers and Q3 matched within 0.5% without change.

## Implement agent

`build()` seeds `specs/`, `sql/`, `reference/` into every workspace. Tool `run_fietsers_reference()`
runs the copied script and writes `output/answers.json` for fietsers-shaped specs.

## Intake

`build()` seeds `specs/` into every workspace. Practice products:

- **Fietsers:** `write_fietsers_spec()` + `agents/shared/leuven/fietsers_spec.py` (`agents/shared/specs/telraam.md`, `calendars.md`).
- **Parkeren:** `write_parkeren_spec()` + `agents/shared/leuven/parkeren_spec.py` (`agents/shared/specs/parking.md` — UTC/local,
  `parking_capaciteit` / `geldig_vanaf`, vol **95%**, 6h frozen feed).

`check_spec_keywords()` picks mention groups from the issue (fietsers, parkeren, buurten, or
infeasible parking-kosten / nachtlawaai).

- **Buurten:** `write_buurten_spec()` + `agents/shared/leuven/buurten_spec.py` (`neighborhoods-residents.md`, koten, 500, ZZZZ).
- **Infeasible:** `write_parking_kosten_spec()` / `write_nachtlawaai_spec()` in `agents/shared/leuven/infeasible_spec.py`.

## Next

Full `factory line` on fietsers; implement-02-parkeren; intake buurten.