-- Households and cars per statistical sector. 2025 uses Statbel's redrawn sectors: its codes do not
-- join to 2022, so compare the two years for the whole city only (Bram, video 2).
-- Inside the ring: deelgemeente Leuven (24062A…) except Station (A17) and Kareelveld (A61). ZZZZ is neither.
with raw as (
    select 2022 as year, cd_sector as sector_code, total_huisH as households, total_wagens as cars
    from read_csv_auto('data/auto_huishoudens_2022.csv')
    union all
    select 2025, cd_sector, ms_tot_hh, ms_tot_cars
    from read_csv_auto('data/auto_huishoudens_2025.csv')
)
select
    *,
    sector_code like '24062A%'
        and sector_code not like '24062A17%'
        and sector_code not like '24062A61%'
        and sector_code not like '%ZZZZ'
        as is_inside_ring,
    sector_code not like '%ZZZZ' as is_locatable
from raw
