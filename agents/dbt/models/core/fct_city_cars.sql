-- One row per year: cars per household for the whole municipality (all sectors added up).
-- Only whole-city figures compare 2025 with earlier years: most sectors got a new code in 2025.
select
    year,
    sum(households) as households,
    sum(cars) as cars,
    sum(cars) / sum(households) as cars_per_household
from {{ ref('stg_cars_households') }}
group by year
