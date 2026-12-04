-- One row per report to the city, as it came in. Dates are already local.
select
    melding_id as report_id,
    gemeld_op as reported_on,
    categorie as category,
    CD_SECTOR as sector_code,
    status,
    opgelost_op as solved_on,
    kanaal as channel
from {{ source('raw', 'meldingen') }}
