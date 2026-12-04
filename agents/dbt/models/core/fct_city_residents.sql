-- One row per year: everyone who lives in the whole municipality of Leuven on 1 January (all sectors,
-- the unplaced ZZZZ sector included).
select
    year,
    sum(statbel_residents) as statbel_residents,
    sum(student_rooms) as student_rooms,
    sum(residents) as residents
from {{ ref('fct_residents') }}
group by year
