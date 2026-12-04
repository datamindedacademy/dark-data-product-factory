-- day_rules(...) with every rule changed: Monday to Saturday, public holidays worked, no crew day
-- off, rainy from 0.5 mm, dry up to 0.2 mm. Recomputed from the calendar and the weather.
select calendar_date, 'six-day week, holidays worked' as problem
from {{ day_rules(working_weekdays=[1, 2, 3, 4, 5, 6], exclude_public_holidays=false, crew_days_off=[],
                  rain_min_mm=0.5, dry_max_mm=0.2) }} as d
where is_working_day <> (isodow(calendar_date) <= 6)
   or is_crew_working_day <> is_working_day
   or coalesce(rain_class, '-') <> case when rain_mm >= 0.5 then 'regen' when rain_mm <= 0.2 then 'droog' else '-' end

union all

-- An extra crew day off (24 December) on top of the city's 11 July.
select calendar_date, 'extra crew day off'
from {{ day_rules(crew_days_off=['07-11', '12-24']) }} as d
where is_crew_working_day <> (is_working_day and strftime(calendar_date, '%m-%d') not in ('07-11', '12-24'))
