-- A requested rule changes only what it is about: day_rules(rain_min_mm=0.5) differs from dim_date
-- in rain_class on the days with 0.5 to 1 mm of rain, and nowhere else.
select city.calendar_date
from {{ ref('dim_date') }} as city
inner join {{ day_rules(rain_min_mm=0.5) }} as requested using (calendar_date)
where city.is_working_day <> requested.is_working_day
   or city.is_crew_working_day <> requested.is_crew_working_day
   or (coalesce(city.rain_class, '-') <> coalesce(requested.rain_class, '-'))
      <> coalesce(requested.rain_mm >= 0.5 and requested.rain_mm < 1, false)
