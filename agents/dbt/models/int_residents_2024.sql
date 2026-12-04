select
  b."CD_SECTOR" as cd_sector,
  b."TX_DESCR_SECTOR_NL" as naam,
  b."TOTAL"::bigint + coalesce(r.rooms, 0) as residents,
  replace(b."OPPERVLAKKTE IN HM²", ',', '.')::double / 100 as km2
from {{ ref('stg_bevolking_2024') }} b
left join {{ ref('int_student_rooms_2024') }} r using (cd_sector)