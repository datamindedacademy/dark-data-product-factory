-- One row per parking per hour: the free places. The feed's times are UTC: converted to local time here.
with local as (
    select
        *,
        timezone('Europe/Brussels', timezone('UTC', tijdstip)) as hour_local
    from {{ source('raw', 'parking_bezetting') }}
)

select
    parking_id,
    tijdstip as hour_utc,
    hour_local,
    cast(hour_local as date) as local_date,
    hour(hour_local) as local_hour,
    vrije_plaatsen as free_places
from local
