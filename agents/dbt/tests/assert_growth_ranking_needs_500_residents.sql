-- Only neighbourhoods with at least 500 residents in the first year get a rank, and ranks start at 1.
select sector_code, from_year, to_year, residents_from, growth_rank
from {{ ref('fct_neighbourhood_growth') }}
where (growth_rank is not null and residents_from < 500)
   or (growth_rank is null and residents_from >= 500)

union all

select null, from_year, to_year, null, min(growth_rank)
from {{ ref('fct_neighbourhood_growth') }}
group by from_year, to_year
having min(growth_rank) <> 1
