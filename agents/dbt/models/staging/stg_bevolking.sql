-- One row per statistical sector per year: Statbel's residents on 1 January of that year.
-- Statbel does not count kot students: they are added in fct_residents.
{% set years = [2022, 2023, 2024] %}
{% for y in years %}
select
    {{ y }} as year,
    CD_SECTOR as sector_code,
    TX_DESCR_SECTOR_NL as sector_name,
    TOTAL as statbel_residents,
    "OPPERVLAKKTE IN HM²" / 100.0 as area_km2,
    CD_SECTOR like '%ZZZZ' as is_unlocated
from {{ source('raw', 'bevolking_' ~ y) }}
{% if not loop.last %}union all{% endif %}
{% endfor %}
