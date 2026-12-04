-- One row per day of the calendar: the city's day rules, in one place.
--   Working day (gewone werkdag): Monday to Friday, minus Belgian public holidays.
--   Crew working day (solve times of reports only): a working day that is not 11 July either.
--   Rainy day (regen): at least 1 mm. Dry day (droog): exactly 0 mm. Anything in between: neither.
with days as (
    select cast(d as date) as calendar_date
    from generate_series(
        cast('{{ var("calendar_start") }}' as date),
        cast('{{ var("calendar_end") }}' as date),
        interval 1 day
    ) as t(d)
),

public_holidays as (
    select holiday_date, holiday_name from {{ ref('holidays') }} where scope = 'public'
),

crew_holidays as (
    select holiday_date from {{ ref('holidays') }} where scope = 'crew'
),

weather as (
    select weather_date, rain_mm from {{ ref('stg_weer') }}
)

select
    days.calendar_date,
    year(days.calendar_date) as year,
    month(days.calendar_date) as month,
    isodow(days.calendar_date) as iso_weekday,
    isodow(days.calendar_date) >= 6 as is_weekend,
    public_holidays.holiday_date is not null as is_public_holiday,
    public_holidays.holiday_name as public_holiday_name,
    isodow(days.calendar_date) <= 5 and public_holidays.holiday_date is null as is_working_day,
    isodow(days.calendar_date) <= 5 and public_holidays.holiday_date is null
        and crew_holidays.holiday_date is null as is_crew_working_day,
    weather.rain_mm,
    case
        when weather.rain_mm >= 1 then 'regen'
        when weather.rain_mm = 0 then 'droog'
    end as rain_class
from days
left join public_holidays on public_holidays.holiday_date = days.calendar_date
left join crew_holidays on crew_holidays.holiday_date = days.calendar_date
left join weather on weather.weather_date = days.calendar_date
