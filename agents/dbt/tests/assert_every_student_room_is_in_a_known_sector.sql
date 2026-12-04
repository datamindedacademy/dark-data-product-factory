-- A room in a sector that is not in the population tables would silently drop out of the residents.
select room_id, sector_code
from {{ ref('stg_koten') }}
where room_type = 'kamer'
  and sector_code not in (select sector_code from {{ ref('stg_bevolking') }})
