-- One row per registered student room (kamer) or studio, with the years it was registered and stopped.
select
    kot_id as room_id,
    CD_SECTOR as sector_code,
    type as room_type,
    geregistreerd_sinds as registered_since,
    stopgezet_in as stopped_in
from {{ source('raw', 'koten') }}
