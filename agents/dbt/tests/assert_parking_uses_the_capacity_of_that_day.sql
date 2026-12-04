-- occupancy uses the capacity valid on that day (latest valid_from on or before it), recomputed here
-- with a correlated subquery instead of the model's asof join.
select h.parking_id, h.hour_local, h.capacity
from {{ ref('fct_parking_hours') }} as h
where h.capacity <> (
    select c.capacity
    from {{ ref('stg_parking_capacity') }} as c
    where c.parking_id = h.parking_id and c.valid_from <= h.local_date
    order by c.valid_from desc
    limit 1
)
