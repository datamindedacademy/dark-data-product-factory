-- One row per parking per capacity change: the capacity from valid_from on.
select
    parking_id,
    geldig_vanaf as valid_from,
    capaciteit as capacity
from {{ source('raw', 'parking_capaciteit') }}
