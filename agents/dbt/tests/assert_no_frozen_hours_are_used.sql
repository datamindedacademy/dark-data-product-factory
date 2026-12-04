-- No hour of a frozen run (more than 6 equal consecutive rows) reaches fct_parking_hours.
select h.parking_id, h.hour_local
from {{ ref('fct_parking_hours') }} as h
inner join {{ ref('int_parking_hours_flagged') }} as f
    on f.parking_id = h.parking_id and f.hour_local = h.hour_local
where f.is_frozen or f.run_length > 6
