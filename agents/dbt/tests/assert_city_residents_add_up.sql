-- The city total is the sum of every sector, the unplaced ZZZZ sector included.
select c.year, c.residents, sum(r.residents) as sum_of_sectors
from {{ ref('fct_city_residents') }} as c
inner join {{ ref('fct_residents') }} as r using (year)
group by c.year, c.residents
having c.residents <> sum(r.residents)
