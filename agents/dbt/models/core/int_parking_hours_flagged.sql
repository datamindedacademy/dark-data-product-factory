-- One row per parking per hour, flagged with the frozen-feed rule: when free_places stays the same
-- for more than 6 consecutive rows of one parking, the sensor is stuck and every hour of that run is
-- frozen (is_frozen), from the first to the last.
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
    count(*) over (partition by parking_id, run_id) > 6 as is_frozen
from runs
