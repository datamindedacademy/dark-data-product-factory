{% macro telraam_complete_days(hour_from, hour_to) %}
{#-
    The complete-day rule for Telraam counts over a window of local hours [hour_from, hour_to):
    one row per counter per local day on which every hour of the window is present and valid
    (uptime 0.5 or more), with the counts summed over the window. A missing hour is never a zero.
    "Tussen 7 en 19 uur" is telraam_complete_days(7, 19): the hours that start at 7 ... 18.
    Use it in a model as a table:  select ... from {{ telraam_complete_days(7, 19) }} as days
-#}
(
    select
        segment_id,
        street,
        deelgemeente,
        local_date,
        is_working_day,
        rain_class,
        sum(bike) as bike,
        sum(car) as car,
        sum(heavy) as heavy,
        sum(pedestrian) as pedestrian
    from {{ ref('fct_telraam_hours') }}
    where local_hour >= {{ hour_from }} and local_hour < {{ hour_to }}
    group by segment_id, street, deelgemeente, local_date, is_working_day, rain_class
    having count(*) filter (where is_valid) = {{ hour_to - hour_from }}
)
{% endmacro %}
