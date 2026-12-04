-- Telraam counter hours that count (Koen, video 6): in Leuven time, uptime at least 0.5, never scaled again.
with raw as (
    select u.*, s.straat, s.deelgemeente
    from read_csv_auto('data/telraam_uren.csv') u
    join read_csv_auto('data/telraam_segmenten.csv') s using (segment_id)
)
select
    segment_id,
    straat as street,
    deelgemeente as district,
    cast(date as timestamp) as hour_utc,
    timezone('Europe/Brussels', timezone('UTC', cast(date as timestamp))) as hour_local,
    cast(timezone('Europe/Brussels', timezone('UTC', cast(date as timestamp))) as date) as day_local,
    hour(timezone('Europe/Brussels', timezone('UTC', cast(date as timestamp)))) as hour_of_day,
    uptime,
    bike,
    car,
    heavy,
    pedestrian,
    try_cast(night as double) as night
from raw
where uptime >= 0.5
