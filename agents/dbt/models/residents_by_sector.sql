-- Everyone who lives in each statistical sector on 1 January (Sara, video 5; Bram, video 2):
-- Statbel plus one resident per student room (kamer, never studio) that counted on that day.
with statbel as (
    select 2022 as year, CD_SECTOR, TOTAL, TX_DESCR_SECTOR_NL, "OPPERVLAKKTE IN HM²" as area_hm2 from read_csv_auto('data/bevolking_2022.csv')
    union all
    select 2023, CD_SECTOR, TOTAL, TX_DESCR_SECTOR_NL, "OPPERVLAKKTE IN HM²" from read_csv_auto('data/bevolking_2023.csv')
    union all
    select 2024, CD_SECTOR, TOTAL, TX_DESCR_SECTOR_NL, "OPPERVLAKKTE IN HM²" from read_csv_auto('data/bevolking_2024.csv')
), rooms as (
    select s.year, s.CD_SECTOR, count(k.kot_id) as student_rooms
    from statbel s
    left join read_csv_auto('data/koten.csv') k
      on k.CD_SECTOR = s.CD_SECTOR
     and k.type = 'kamer'
     and k.geregistreerd_sinds < s.year
     and (k.stopgezet_in is null or k.stopgezet_in >= s.year)
    group by 1, 2
)
select
    s.year,
    s.CD_SECTOR as sector_code,
    s.TX_DESCR_SECTOR_NL as sector_name,
    s.TOTAL as statbel_residents,
    r.student_rooms,
    s.TOTAL + r.student_rooms as residents,
    -- Statbel writes the area in hm² with a decimal comma; 100 hm² = 1 km²
    try_cast(replace(cast(s.area_hm2 as varchar), ',', '.') as double) / 100 as area_km2,
    s.CD_SECTOR not like '%ZZZZ' as is_neighbourhood,
    -- Inside the ring: deelgemeente Leuven (24062A…) except Station (A17) and Kareelveld (A61). ZZZZ is neither.
    s.CD_SECTOR like '24062A%'
        and s.CD_SECTOR not like '24062A17%'
        and s.CD_SECTOR not like '24062A61%'
        and s.CD_SECTOR not like '%ZZZZ'
        as is_inside_ring
from statbel s
join rooms r using (year, CD_SECTOR)
