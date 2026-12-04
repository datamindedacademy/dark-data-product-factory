-- Student housing register: one row per kot (room or studio).
select kot_id, CD_SECTOR as cd_sector, type, geregistreerd_sinds::integer as geregistreerd_sinds,
       try_cast(stopgezet_in as integer) as stopgezet_in
from read_csv('data/koten.csv', all_varchar=true)
