-- One row per neighbourhood per pair of years: growth in residents from from_year to to_year.
-- A growth ranking only counts neighbourhoods with at least 500 residents in the first year
-- (is_eligible_for_ranking); growth_rank is 1 for the fastest of those, null for the others.
with neighbourhoods as (
    select * from {{ ref('fct_residents') }} where is_neighbourhood
),

pairs as (
    select
        first_year.sector_code,
        first_year.sector_name,
        first_year.year as from_year,
        last_year.year as to_year,
        first_year.residents as residents_from,
        last_year.residents as residents_to,
        100.0 * (last_year.residents - first_year.residents) / first_year.residents as growth_pct,
        first_year.residents >= 500 as is_eligible_for_ranking
    from neighbourhoods as first_year
    inner join neighbourhoods as last_year
        on last_year.sector_code = first_year.sector_code
        and last_year.year > first_year.year
),

ranked as (
    select
        sector_code,
        from_year,
        to_year,
        rank() over (partition by from_year, to_year order by growth_pct desc) as growth_rank
    from pairs
    where is_eligible_for_ranking
)

select
    pairs.*,
    ranked.growth_rank
from pairs
left join ranked using (sector_code, from_year, to_year)
