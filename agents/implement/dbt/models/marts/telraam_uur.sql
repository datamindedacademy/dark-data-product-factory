-- Reliable Telraam hours in local time. Hours with uptime below 0.5 are dropped, not patched.
-- Counts are already scaled by Telraam for downtime: never scale them again.
-- `night` is traffic counted in the dark: in neither bike nor car.
select
    segment_id,
    straat,
    deelgemeente,
    uur_lokaal,
    uur_lokaal::date as datum,
    hour(uur_lokaal) as uur,
    uptime,
    heavy,
    car,
    bike,
    pedestrian,
    night
from {{ ref('stg_telraam') }}
where uptime >= 0.5
