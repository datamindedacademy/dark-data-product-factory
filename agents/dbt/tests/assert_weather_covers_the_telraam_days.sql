-- Every day with Telraam counts in 2024-2025 has weather, so no rain question loses days silently.
select distinct h.local_date
from {{ ref('fct_telraam_hours') }} as h
inner join {{ ref('dim_date') }} as d on d.calendar_date = h.local_date
where year(h.local_date) between 2024 and 2025
  and d.rain_mm is null
