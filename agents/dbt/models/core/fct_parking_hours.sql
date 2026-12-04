-- One row per parking per usable hour (frozen hours left out), in local time.
--   occupancy = 1 - free places / the capacity valid on that day (the latest valid_from on or before
--   the local date), not today's capacity.
--   is_full: occupancy of 95% or more (free places at most 5% of the capacity).
with hours as (
    select * from {{ ref('int_parking_hours_flagged') }} where not is_frozen
)

select
    hours.parking_id,
    parkings.parking_name,
    hours.hour_local,
    hours.local_date,
    hours.local_hour,
    isodow(hours.local_date) as iso_weekday,
    hours.free_places,
    capacity.capacity,
    1 - hours.free_places / capacity.capacity as occupancy,
    hours.free_places * 20 <= capacity.capacity as is_full
from hours
inner join {{ ref('stg_parkings') }} as parkings using (parking_id)
asof inner join {{ ref('stg_parking_capacity') }} as capacity
    on capacity.parking_id = hours.parking_id
    and capacity.valid_from <= hours.local_date
