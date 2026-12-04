-- Statbel residents on 1 January per statistical sector (= neighbourhood), 2022 to 2024.
-- Files use | as separator, a decimal comma, and differ in date format (not needed here).
{% set files = {2022: 'bevolking_2022', 2023: 'bevolking_2023', 2024: 'bevolking_2024'} %}
{% for jaar, f in files.items() %}
select
    {{ jaar }} as jaar,
    CD_SECTOR as cd_sector,
    TX_DESCR_SECTOR_NL as buurt,
    TOTAL::integer as statbel,
    try_cast(replace("OPPERVLAKKTE IN HM²", ',', '.') as double) as oppervlakte_hm2
from read_csv('data/{{ f }}.csv', delim='|', header=true, all_varchar=true)
{% if not loop.last %}union all{% endif %}
{% endfor %}
