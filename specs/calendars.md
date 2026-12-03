# Calendars, working days, and weather days

Owner: Bram Wouters, City data team (shared definitions)

Applies when: filtering to working days, computing resolution time, averaging mobility over “normal” days, or classifying dry vs rainy days.

Context: crew chief corrected a lamp fix duration (July 9–15); cycling stats initially included Easter Monday; rain comparison needed official thresholds.

## Definitions

- **Working day**: Monday through Friday, excluding Belgian **public holidays**.
- **Crew working day**: same as working day, and also excluding **11 July** (Flemish holiday — not a public holiday, but city crews are off).
- **Public holiday (2025)**: New Year's Day; Easter Monday (21 April); 1 May; Ascension (29 May); Whit Monday (9 June); 21 July; 15 August; 1 November; 11 November; Christmas Day.
- **Rainy day**: at least **1 mm** precipitation (Weather Institute rule).
- **Dry day**: **0 mm** precipitation.
- **In-between day**: neither rainy nor dry (do not lump with rainy or dry unless the question asks otherwise).

## Rules

- For **resolution time** (how fast something is solved): count **crew working days** only; the **day the report arrived does not count**; the **day it was solved counts**.
- Example: reported Wednesday 9 July, fixed Tuesday 15 July → **3** crew working days (Thu=1, Fri 11 Jul excluded, Mon=2, Tue solve day=3).
- For **mobility averages** over a “normal working day” (*gewone werkdag*): use **working days**, not public holidays (same 2025 list above).
- For **rain vs dry comparisons**: use the 1 mm / 0 mm definitions only — not “a few drops”.

## Edge cases

- 11 July affects **crew** metrics, not necessarily every “working day” filter — use crew working days only when measuring crew SLA or solve time.
- Public holiday list is stated for **2025** in the source; other years need the calendar for that year.

## See also

- [citizen-reports.md](citizen-reports.md) — resolution time and reports
- [resident-requests.md](resident-requests.md) — municipality-wide cycling and working-day averages
- [telraam.md](telraam.md) — UTC vs local time (not holidays)