-- One row per statistical sector per year: households and cars. The 2025 table uses the 2025 sector
-- codes: most sectors were recoded or split, only some kept their old code, so a per-sector join across
-- 2025 silently drops or mismatches sectors. sector_code_system says which codes a row uses.
select
    2022 as year,
    cd_sector as sector_code,
    'until_2024' as sector_code_system,
    total_huisH as households,
    total_wagens as cars
from {{ source('raw', 'auto_huishoudens_2022') }}

union all

select
    2025 as year,
    cd_sector as sector_code,
    'from_2025' as sector_code_system,
    ms_tot_hh as households,
    ms_tot_cars as cars
from {{ source('raw', 'auto_huishoudens_2025') }}
