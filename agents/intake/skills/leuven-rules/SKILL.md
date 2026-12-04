---
name: leuven-rules
description: City counting rules from workspace specs/. Use when a resident question involves Telraam, gewone werkdag, rain, parking, meldingen, or buurt.
---

# Leuven rules (workspace copy)

Canonical rules live in `specs/` (start with `specs/README.md`). Read the owner file for each domain:
`telraam.md`, `calendars.md`, `parking.md`, etc.

## Intake output

For each question in `output/spec.json`, the **definition** must say: which tables, which filters,
which counting rules, and how to aggregate — so implement cannot guess.

## Telraam / fietsers (Brusselsestraat, Q1–Q3)

Read `specs/telraam.md` and `specs/calendars.md`. Definitions must mention:

- `telraam_uren`, `telraam_segmenten`, and `weer` where needed
- **uptime** threshold (hours below ½ invalid)
- **UTC** / **local time** (timezone conversion)
- **regen**: at least **1 mm**; droog 0 mm (Q3)

When the issue matches the fietsers practice product, your **first** tool call must be
**`write_fietsers_spec()`**, then **`check_spec_keywords()`**. Do not read specs/ or run_sql first.

## Parking / parkeren (Ladeuze, Q1–Q3)

Read `specs/parking.md`. Definitions must mention:

- `parking_bezetting`, `parkings`, **parking_capaciteit**, **geldig_vanaf** (capacity on that day)
- **UTC** / **local time** (Europe/Brussels)
- **vol** at **95%** (0.95) occupancy
- 6-hour unchanged free-places runs excluded from the series

**First** tool: **`write_parkeren_spec()`**, then **`check_spec_keywords()`** for the parkeren product.

## Buurten / residents (Naamsestraat-Noord, Q1–Q4)

Read `specs/neighborhoods-residents.md` and `specs/student-rooms.md`. Definitions must mention:

- Statbel `bevolking_<year>` sectors; **bewoners** = Statbel + **student koten/kamer** (one per room)
- **ZZZZ** / niet te lokaliseren sectors excluded from neighbourhood rankings
- Growth rankings: only sectors with **≥ 500** residents in the **first** comparison year

**First** tool: **`write_buurten_spec()`**, then **`check_spec_keywords()`** for the buurten product.

## Meldingen / citizen reports (Q1–Q3)

Read `specs/citizen-reports.md` and `specs/calendars.md` (crew working days). Definitions must mention:

- `meldingen`, **exclude wijkploeg**
- deduplication (**3 days**, first resident report)
- **crew working days** for solve time

**First** tool: **`write_meldingen_spec()`**, then **`check_spec_keywords()`**.

## Infeasible or needs clarification

- **Parking cost / queue** (tariff, payment, waiting at entry): data has occupancy only →
  `needs_clarification`; use **`write_parking_kosten_spec()`** and mention tariff/price/payment and queue/waiting.
- **Night noise** (Oude Markt, dB): no sound table in `data/` → `infeasible`; use
  **`write_nachtlawaai_spec()`** and state **no noise** / **no data** / **no table**.