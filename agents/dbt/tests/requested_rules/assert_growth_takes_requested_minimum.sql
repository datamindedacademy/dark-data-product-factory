-- neighbourhood_growth(growth_min_residents=300): ranked exactly when there were at least 300
-- residents in the first year, ranks recomputed over those.
with requested as (
    select * from {{ neighbourhood_growth(growth_min_residents=300) }} as g
),

expected as (
    select sector_code, from_year, to_year,
           rank() over (partition by from_year, to_year order by growth_pct desc) as growth_rank
    from requested
    where residents_from >= 300
)

select requested.sector_code, requested.from_year, requested.to_year
from requested
left join expected using (sector_code, from_year, to_year)
where requested.growth_rank is distinct from expected.growth_rank
