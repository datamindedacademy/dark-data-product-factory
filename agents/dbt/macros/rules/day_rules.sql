{% macro day_rules(working_weekdays=none, exclude_public_holidays=none, crew_days_off=none,
                   rain_min_mm=none, dry_max_mm=none) %}
{#- One row per day of the calendar with the day rules: working day, crew working day, rain class.
    Without arguments these are the city's rules (the model dim_date). Pass an argument for a rule a
    question asks for, e.g. day_rules(rain_min_mm=0.5) or day_rules(working_weekdays=[1,2,3,4,5,6]).
-#}
{%- set weekdays = rule('working_weekdays', working_weekdays) -%}
{%- set exclude_holidays = rule('exclude_public_holidays', exclude_public_holidays) -%}
{%- set crew_off = rule('crew_days_off', crew_days_off) -%}
{%- set rain_min = rule('rain_min_mm', rain_min_mm) -%}
{%- set dry_max = rule('dry_max_mm', dry_max_mm) -%}
(
    with days as (
        select cast(d as date) as calendar_date
        from generate_series(
            cast('{{ var("calendar_start") }}' as date),
            cast('{{ var("calendar_end") }}' as date),
            interval 1 day
        ) as t(d)
    ),

    public_holidays as (
        select holiday_date, holiday_name from {{ ref('holidays') }}
    ),

    weather as (
        select weather_date, rain_mm from {{ ref('stg_weer') }}
    ),

    flagged as (
        select
            days.calendar_date,
            public_holidays.holiday_date is not null as is_public_holiday,
            public_holidays.holiday_name as public_holiday_name,
            isodow(days.calendar_date) in ({{ sql_list(weekdays) }})
                {% if exclude_holidays %}and public_holidays.holiday_date is null{% endif %} as is_working_day,
            weather.rain_mm
        from days
        left join public_holidays on public_holidays.holiday_date = days.calendar_date
        left join weather on weather.weather_date = days.calendar_date
    )

    select
        calendar_date,
        year(calendar_date) as year,
        month(calendar_date) as month,
        isodow(calendar_date) as iso_weekday,
        isodow(calendar_date) >= 6 as is_weekend,
        is_public_holiday,
        public_holiday_name,
        is_working_day,
        is_working_day
            {% if crew_off | length > 0 %}and strftime(calendar_date, '%m-%d') not in ({{ sql_list(crew_off) }}){% endif %}
            as is_crew_working_day,
        rain_mm,
        case
            when rain_mm >= {{ rain_min }} then 'regen'
            when rain_mm <= {{ dry_max }} then 'droog'
        end as rain_class
    from flagged
)
{% endmacro %}
