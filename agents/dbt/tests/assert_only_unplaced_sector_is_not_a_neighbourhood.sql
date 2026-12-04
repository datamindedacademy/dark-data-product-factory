-- is_neighbourhood is false exactly for the ZZZZ sector, which has no area (0) and so no density.
select year, sector_code
from {{ ref('fct_residents') }}
where is_neighbourhood = (sector_code like '%ZZZZ')
   or (not is_neighbourhood and (area_km2 > 0 or residents_per_km2 is not null))
