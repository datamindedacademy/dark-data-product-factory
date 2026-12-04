-- parking_hours(full_occupancy=0.9): full from 90%.
select parking_id, hour_local, 'full from 90%' as problem
from {{ parking_hours(full_occupancy=0.9) }} as h
where is_full <> (round(occupancy, 9) >= 0.9)

union all

-- parking_hours(capacity_of_that_day=false): today's capacity on every hour.
select h.parking_id, h.hour_local, 'today''s capacity'
from {{ parking_hours(capacity_of_that_day=false) }} as h
inner join {{ ref('stg_parkings') }} as parkings using (parking_id)
where h.capacity <> parkings.current_capacity

union all

-- parking_hours(frozen_min_rows=4): no hour from a run of 4 or more equal rows is used ...
select h.parking_id, h.hour_local, 'frozen from 4 rows: used'
from {{ parking_hours(frozen_min_rows=4) }} as h
inner join {{ ref('int_parking_hours_flagged') }} as f using (parking_id, hour_local)
where f.run_length >= 4

union all

-- ... and every usable hour from a shorter run still is.
select city.parking_id, city.hour_local, 'frozen from 4 rows: lost'
from {{ ref('fct_parking_hours') }} as city
inner join {{ ref('int_parking_hours_flagged') }} as f using (parking_id, hour_local)
left join {{ parking_hours(frozen_min_rows=4) }} as h using (parking_id, hour_local)
where f.run_length < 4 and h.parking_id is null
