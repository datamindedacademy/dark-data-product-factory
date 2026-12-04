select
  "CD_SECTOR" as cd_sector,
  count(*)::bigint as rooms
from {{ ref('stg_koten') }}
where type = 'kamer'
  and try_cast(geregistreerd_sinds as integer) < 2024
  and (
    stopgezet_in is null
    or trim(cast(stopgezet_in as varchar)) = ''
    or try_cast(stopgezet_in as integer) >= 2024
  )
group by 1