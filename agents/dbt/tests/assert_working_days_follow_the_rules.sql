-- A working day is Monday to Friday minus public holidays; a crew working day is also not one of the
-- crews' days off (crew_days_off, 11 July). Recomputed from the calendar, the seed and the vars,
-- independently of the day_rules macro.
select calendar_date
from {{ ref('dim_date') }} as d
where is_working_day <> (
        isodow(calendar_date) between 1 and 5
        and calendar_date not in (select holiday_date from {{ ref('holidays') }})
    )
   or is_crew_working_day <> (
        is_working_day
        and strftime(calendar_date, '%m-%d') not in ({{ sql_list(var('crew_days_off')) }})
    )
