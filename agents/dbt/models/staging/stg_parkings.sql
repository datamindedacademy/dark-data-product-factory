-- One row per parking: its name. current_capacity is only today's capacity: use fct_parking_hours.
select
    parking_id,
    naam as parking_name,
    capaciteit as current_capacity
from {{ source('raw', 'parkings') }}
