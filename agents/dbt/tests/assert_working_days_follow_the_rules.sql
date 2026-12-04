-- A working day is Monday to Friday minus public holidays; a crew working day is also not 11 July.
-- Recomputed here from the calendar and the seed, independently of dim_date's own logic.
select calendar_date
from {{ ref('dim_date') }} as d
where is_working_day <> (
        isodow(calendar_date) between 1 and 5
        and calendar_date not in (select holiday_date from {{ ref('holidays') }} where scope = 'public')
    )
   or is_crew_working_day <> (
        is_working_day
        and not (month(calendar_date) = 7 and day(calendar_date) = 11)
    )
