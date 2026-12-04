{% macro parking_hours_flagged(frozen_min_rows=none) %}
{#- One row per parking per hour with the frozen-feed flag: a run of at least frozen_min_rows equal
    consecutive values of free_places is frozen, every hour of it (the city's rule: 7, more than 6).
    Without arguments this is the model int_parking_hours_flagged. -#}
(
    with hours as (
        select
            *,
            lag(free_places) over (partition by parking_id order by hour_utc) as previous_free_places
        from {{ ref('stg_parking_hours') }}
    ),

    runs as (
        select
            *,
            sum(case when free_places = previous_free_places then 0 else 1 end) over (
                partition by parking_id order by hour_utc rows unbounded preceding
            ) as run_id
        from hours
    )

    select
        parking_id,
        hour_utc,
        hour_local,
        local_date,
        local_hour,
        free_places,
        count(*) over (partition by parking_id, run_id) as run_length,
        count(*) over (partition by parking_id, run_id) >= {{ rule('frozen_min_rows', frozen_min_rows) }} as is_frozen
    from runs
)
{% endmacro %}

{% macro parking_hours(full_occupancy=none, frozen_min_rows=none, capacity_of_that_day=none) %}
{#- One row per parking per usable hour (frozen hours left out), in local time. occupancy = 1 - free
    places / capacity, with the capacity valid on that day (the city's rule) or today's capacity when
    capacity_of_that_day=false. is_full: occupancy of at least full_occupancy (the city's rule: 0.95).
    Without arguments this is the model fct_parking_hours. -#}
{%- set full = rule('full_occupancy', full_occupancy) -%}
{%- set that_day = rule('capacity_of_that_day', capacity_of_that_day) -%}
{%- set flagged = ref('int_parking_hours_flagged') if is_city_rule({'frozen_min_rows': frozen_min_rows})
                  else parking_hours_flagged(frozen_min_rows) -%}
(
    with hours as (
        select * from {{ flagged }} as f where not is_frozen
    ),

    with_capacity as (
        select
            hours.parking_id,
            parkings.parking_name,
            hours.hour_local,
            hours.local_date,
            hours.local_hour,
            isodow(hours.local_date) as iso_weekday,
            hours.free_places,
            {% if that_day %}capacity.capacity{% else %}parkings.current_capacity{% endif %} as capacity
        from hours
        inner join {{ ref('stg_parkings') }} as parkings using (parking_id)
        {% if that_day %}
        asof inner join {{ ref('stg_parking_capacity') }} as capacity
            on capacity.parking_id = hours.parking_id
            and capacity.valid_from <= hours.local_date
        {% endif %}
    )

    select
        *,
        1 - free_places / capacity as occupancy,
        -- compared on free places, with a small margin, so 95% exactly is full despite float rounding
        free_places <= (1 - {{ full }}) * capacity + 1e-9 as is_full
    from with_capacity
)
{% endmacro %}
