-- Rain per day with the city's classification: rainy >= 1 mm, dry = exactly 0 mm, in between neither.
select
    datum,
    neerslag_mm,
    case when neerslag_mm >= 1 then 'regen' when neerslag_mm = 0 then 'droog' end as dag_type
from {{ ref('stg_weer') }}
