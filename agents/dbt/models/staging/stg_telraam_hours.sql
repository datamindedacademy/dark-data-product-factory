-- One row per Telraam counter per hour. Telraam's times are UTC: converted to local time here, once.
-- Counts are kept as published: Telraam already corrected them for downtime, never scale them up.
-- The night column is left out on purpose: it is traffic the camera could not classify in the dark.
with source as (
    select * from {{ source('raw', 'telraam_uren') }}
),

local as (
    select
        *,
        timezone('Europe/Brussels', timezone('UTC', "date")) as hour_local
    from source
)

select
    segment_id,
    "date" as hour_utc,
    hour_local,
    cast(hour_local as date) as local_date,
    hour(hour_local) as local_hour,
    uptime,
    uptime >= 0.5 as is_valid,
    bike,
    car,
    heavy,
    pedestrian
from local
