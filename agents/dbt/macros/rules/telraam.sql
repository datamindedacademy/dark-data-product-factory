{% macro telraam_hours(telraam_min_uptime=none) %}
{#- One row per Telraam counter per hour in local time, with its street and deelgemeente.
    is_valid: uptime of at least telraam_min_uptime (the city's rule: 0.5). Without arguments this is
    the model fct_telraam_hours. -#}
(
    select
        hours.segment_id,
        segments.street,
        segments.deelgemeente,
        hours.hour_utc,
        hours.hour_local,
        hours.local_date,
        hours.local_hour,
        hours.uptime,
        hours.uptime >= {{ rule('telraam_min_uptime', telraam_min_uptime) }} as is_valid,
        hours.bike,
        hours.car,
        hours.heavy,
        hours.pedestrian
    from {{ ref('stg_telraam_hours') }} as hours
    inner join {{ ref('stg_telraam_segments') }} as segments using (segment_id)
)
{% endmacro %}

{% macro telraam_complete_days(hour_from, hour_to, telraam_min_uptime=none) %}
{#- The complete-day rule for a window of local hours [hour_from, hour_to): one row per counter per
    local day on which every hour of the window is present and valid, counts summed over the window.
    A missing hour is never a zero. "Tussen 7 en 19 uur" is telraam_complete_days(7, 19).
    Join day_rules() (or dim_date) on local_date for working days and rain. -#}
{%- set hours = ref('fct_telraam_hours') if is_city_rule({'telraam_min_uptime': telraam_min_uptime})
                else telraam_hours(telraam_min_uptime) -%}
(
    select
        segment_id,
        street,
        deelgemeente,
        local_date,
        sum(bike) as bike,
        sum(car) as car,
        sum(heavy) as heavy,
        sum(pedestrian) as pedestrian
    from {{ hours }} as hours
    where local_hour >= {{ hour_from }} and local_hour < {{ hour_to }}
    group by segment_id, street, deelgemeente, local_date
    having count(*) filter (where is_valid) = {{ hour_to - hour_from }}
)
{% endmacro %}
