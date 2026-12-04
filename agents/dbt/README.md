# The Leuven dbt project

The city's rules as tested models. This folder is a template: the line copies it to
`output/dbt` in the workspace, implement writes `models/answers.sql` for the request, and the
organisers rebuild it for the governance points
([the contract](../../docs/capstone-day.md#the-dbt-project-your-line-delivers)).

> **How the agents use it.** Every station's `build()` calls `agents/dbt_tools.py` `prepare()`: it
> copies this folder to `output/dbt` and builds the models once. Tools: `list_models` (rules, macros,
> models), `query_models` (SQL on the models, jinja allowed), and for implement `build_answers`
> (builds `answers.sql`, writes `answers.json`). `agents/rules.md` is still in the prompts too.

## Run it

From a workspace folder that has `data/` (in a run: the workspace; by hand: a folder with a copy of
`data/raw` as `data/` and this folder as `output/dbt`):

```bash
dbt build --project-dir output/dbt --profiles-dir output/dbt
```

`build` loads the seed, builds every model and runs every test. A failing test fails the build.

## Two kinds of rules

`agents/rules.md` mixes two kinds of rules. Only the first kind belongs in dbt.

**Data rules: how a number is computed.** Built into a model, checked by a test.

| Rule | Model | Tested by |
|---|---|---|
| Hourly times are UTC: convert to Europe/Brussels | `stg_telraam_hours`, `stg_parking_hours` | `between` on `local_hour` |
| Working day = Mon-Fri minus public holidays | `dim_date.is_working_day` | unit test `working_days_crew_day_and_rain_classes`, `assert_working_days_follow_the_rules`, `assert_ten_public_holidays_every_year` |
| 11 July is off for the crews only (solve times) | `dim_date.is_crew_working_day` | the same unit test and data test |
| Rainy = at least 1 mm, dry = exactly 0 mm, in between neither | `dim_date.rain_class` | the same unit test, `assert_rain_classes_follow_the_thresholds` |
| Telraam hours with uptime below 0.5 are left out | `fct_telraam_hours.is_valid` | `assert_telraam_complete_days_rule` |
| Telraam counts are never scaled up, night is not bikes or cars | `stg_telraam_hours` (counts as published, no `night`) | column tests |
| A window of hours counts complete days only, no zero for a gap | macro `telraam_complete_days` | `assert_telraam_complete_days_rule` |
| Neighbourhood = statistical sector; ZZZZ is not one, but is in city totals | `fct_residents.is_neighbourhood`, `fct_city_residents` | `assert_only_unplaced_sector_is_not_a_neighbourhood`, `assert_city_residents_add_up` |
| Residents = Statbel + rooms (kamer, never studios) | `fct_residents.residents` | unit test `residents_add_student_rooms_on_1_january`, `assert_every_student_room_is_in_a_known_sector` |
| A room counts on 1 January of Y when registered before Y and not stopped before Y | `fct_residents.student_rooms` | the same unit test |
| A growth ranking needs 500 residents in the first year | `fct_neighbourhood_growth.growth_rank` | unit test `growth_ranking_needs_500_residents_in_the_first_year`, `assert_growth_ranking_needs_500_residents` |
| Reports from residents leave wijkploeg out | `int_reports_flagged.is_crew_report`, `fct_resident_reports` | unit test `repeats_and_crew_reports`, `assert_resident_reports_have_no_crew_or_repeats` |
| A report within 3 days of the previous one (same category and sector) is a repeat | `int_reports_flagged.is_repeat` | the same unit test and data test |
| Solve time in working days, from the day after the report to the solved day | `fct_resident_reports.solve_working_days` | unit test `solve_time_in_crew_working_days`, `assert_solve_days_count_crew_working_days` |
| Occupancy = 1 - free / the capacity valid on that day | `fct_parking_hours.occupancy` | unit test `parking_capacity_of_that_day_and_full_at_95_percent`, `assert_parking_uses_the_capacity_of_that_day` |
| Full (vol) = 95% or more | `fct_parking_hours.is_full` | the same unit test |
| A value frozen for more than 6 rows is a dead feed | `int_parking_hours_flagged.is_frozen` | unit test `frozen_feed_is_more_than_6_equal_rows`, `assert_no_frozen_hours_are_used` |
| Cars per household across 2025: whole city only | `fct_city_cars` | column tests |

**Interpretation rules: how a question is read.** No model can apply these: they stay text, in
[`agents/interpretation.md`](../interpretation.md). Leuven is the whole municipality, "per werkdag"
is a mean, "now" is 2024, residents means everyone, which Telraam rule a question with or without
hours needs, the 2025 sector codes, the crew exception for reports, the night limit, and what to do
when the data cannot answer.

## Layers

```
sources.yml          the CSV files in data/, read with their own delimiter and decimal settings
seeds/holidays.csv   Belgian public holidays, 2023-2026 (the crews' 11 July is the var crew_days_off)
models/staging/      one model per CSV: names, types, UTC to local time. No rules.
models/core/         the city's rules, each in exactly one model:
  dim_date                    working day, crew working day, rain class per day
  fct_telraam_hours           counter hours in local time, valid flag (join dim_date for day rules)
  fct_residents               residents per sector per year (Statbel + rooms)
  fct_city_residents          residents of the whole city per year
  fct_neighbourhood_growth    growth per sector per pair of years, 500-resident ranking
  int_reports_flagged         every report with crew and repeat flags
  fct_resident_reports        the problems residents reported, with solve working days
  int_parking_hours_flagged   every parking hour with the frozen-feed flag
  fct_parking_hours           usable parking hours, occupancy on that day's capacity, full
  fct_city_cars               cars per household for the whole city, 2022 and 2025
macros/rules/        every rule as a macro whose defaults are the city's rules (vars in
                     dbt_project.yml); each core model above is its macro called with no arguments:
  day_rules(...)  telraam_hours(...)  telraam_complete_days(hour_from, hour_to, ...)
  residents(...)  neighbourhood_growth(...)  reports_flagged(...)  resident_reports(...)
  parking_hours_flagged(...)  parking_hours(...)
models/answers.sql   the answers to the request: rewritten by implement every time
```

## answers.sql

One row per number: `question` (Q1), `key` (the key in the answer format, `''` for a single number)
and `value`. Select from the core models, never from the CSV files, so the governance score counts
the tested models behind the answers. For example, bikes per working day between 7 and 19 h:

```sql
select 'Q1' as question, '' as key, avg(bike) as value
from {{ telraam_complete_days(7, 19) }} as days
inner join {{ ref('dim_date') }} as dim_date on dim_date.calendar_date = days.local_date
where street = 'Gemeentestraat' and year(local_date) = 2025 and is_working_day
```

## A rule the request defines itself

Pass the request's value to the macro, for that question only; the other questions keep the city's
rule. "Rainy from 0.5 mm" is `{{ day_rules(rain_min_mm=0.5) }}` in place of `ref('dim_date')`;
"include studios" is `{{ residents(student_room_types=['kamer', 'studio']) }}`. Never change a
model or a var for one request. `tests/requested_rules/` checks that every argument works and that
a changed rule changes nothing else.

## Tests

- **Column tests** in `_staging.yml`, `_core.yml` and `answers.yml`: every declared column has one.
  The governance score counts the share of declared columns behind `answers` that have a test.
- **Unit tests** in `models/core/_unit_tests.yml`: each rule on a small hand-made input, with the
  edge a wrong rule gets wrong (0.4 mm, 11 July, a room stopped in the year itself, 6 against 7
  frozen rows, a repeat after 3 against 4 days).
- **Data tests** in `tests/`: each rule recomputed a second way on the real data.

A test that fails means a rule is broken: fix the model, never the test, unless the rule changed.
