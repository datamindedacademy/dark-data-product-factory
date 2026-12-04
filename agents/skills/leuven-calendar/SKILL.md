---
name: leuven-calendar
description: How the City of Leuven counts days. Use for any question about working days ("gewone werkdag", "werkdagen"), public holidays, 11 July, how long something took to solve (resolution time in days), or rainy and dry days.
---

# Leuven's calendar

Dates are rules, not reasoning: use the tools, never work out a weekday or a holiday yourself.

## Definitions

- **Working day**: Monday to Friday, not a Belgian public holiday.
- **Crew working day**: a working day that is not **11 July** (Flemish holiday: not a public holiday, but the city's crews are off).
- **Public holidays 2025**: 1 January, 21 April (Easter Monday), 1 May, 29 May (Ascension), 9 June (Whit Monday), 21 July, 15 August, 1 November, 11 November, 25 December. Other years: the tools know them.
- **Rainy day**: at least **1 mm** of rain. **Dry day**: exactly **0 mm**. A day in between is neither: leave it out of both.

## Which one to use

| Question | Use |
|---|---|
| a "normal working day" (gewone werkdag), e.g. traffic or cycling averages | **working days** |
| how fast something was solved (opgelost, doorlooptijd, resolution time) | **crew working days**: the report day does not count, the solve day does |
| rain versus dry | the 1 mm / 0 mm rule, nothing else |

Example: reported Wednesday 9 July 2025, solved Tuesday 15 July → **3** crew working days (Thu 10 = 1, Fri 11 July skipped, Mon 14 = 2, Tue 15 = 3).

## The tools

- `check_date("2025-07-11")`: is one date a working day and a crew working day, and why not.
- `resolution_days("2025-07-09", "2025-07-15")`: crew working days for one report.
- `write_calendar(2024, 2025)`: writes `output/calendar.csv` (date, weekday, public_holiday, working_day, crew_working_day). Join it in your analysis for many rows:

```sql
-- normal working days only
select ... from t join read_csv_auto('output/calendar.csv') c on c.date = t.day where c.working_day

-- resolution time per report, in crew working days
select m.melding_id,
       (select count(*) from read_csv_auto('output/calendar.csv') c
        where c.crew_working_day and c.date > m.gemeld_op and c.date <= m.opgelost_op) as days
from meldingen m
```

## Watch out

- Hourly data is in **UTC**: convert to local time (Europe/Brussels) **before** taking the date, otherwise late-evening hours land on the wrong day.
- 11 July only matters for crew metrics (resolution time), not for a normal working day.
