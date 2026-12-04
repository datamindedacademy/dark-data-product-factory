## How to read a request

The city's data rules (working days, rain, residents, repeats, occupancy, ...) are built into the
dbt models in `output/dbt`: select from them instead of computing a rule again. The rules below are
about what a question means, so no model can apply them for you.

**Leuven is the whole municipality.** "Leuven", "in de stad" or "in heel Leuven" means every
deelgemeente: Leuven, Heverlee, Kessel-Lo, Wilsele and Wijgmaal. Only filter on a part of the city
when the request names that part.

**"Op een gewone werkdag", "per werkdag" or "per dag" asks for the mean per day** over the days that
count, not the total over the period.

**"Now", "current" or no year means the latest population: 1 January 2024.**

**A neighbourhood (buurt, wijk) is a Statbel statistical sector** (`sector_code`), not a district or
a postcode.

**Residents (inwoners, bewoners) means everyone who lives there:** `fct_residents.residents` and
`fct_city_residents.residents`, never Statbel's figure alone.

**A question that names hours** ("tussen 7 en 19 uur") uses `telraam_complete_days(hour_from,
hour_to)`. **A question without hours**, such as a share over a year, uses every valid hour of
`fct_telraam_hours`.

**Comparisons across 2025 by neighbourhood are not possible:** most sectors got a new code in 2025.
Answer for the whole city (`fct_city_cars`) when that answers the question; otherwise set the
question to "infeasible" with that reason.

**Reports from residents leave the city's own crew out** (`fct_resident_reports`), unless the
request asks about the crew itself; then use `int_reports_flagged`.

**In the dark, Telraam cannot tell bikes from cars.** When a question compares winter with summer,
or its window has hours that are dark in winter, write that limit in "assumptions".

**When the data does not hold what a question needs, the question is "infeasible"**: say in one
sentence what is missing ("there is no table with noise measurements").
