-- One row per counter segment per hour. `date` is UTC and unlabelled: convert to Europe/Brussels.
select
    u.segment_id,
    u.date as uur_utc,
    (u.date at time zone 'UTC') at time zone 'Europe/Brussels' as uur_lokaal,
    u.uptime,
    u.heavy,
    u.car,
    u.bike,
    u.pedestrian,
    try_cast(u.night as double) as night,
    s.straat,
    s.deelgemeente
from read_csv('data/telraam_uren.csv') as u
join read_csv('data/telraam_segmenten.csv') as s using (segment_id)
