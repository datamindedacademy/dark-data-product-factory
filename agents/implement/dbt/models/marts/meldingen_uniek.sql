-- Resident reports, each problem once.
-- Left out: channel wijkploeg (the city's own crew logging its rounds).
-- A report is a duplicate of an earlier resident report with the same categorie and sector at most
-- 3 days before it; only the first report counts.
with inwoners as (
    select * from {{ ref('stg_meldingen') }} where kanaal <> 'wijkploeg'
)
select m.*
from inwoners m
where not exists (
    select 1 from inwoners e
    where e.categorie = m.categorie and e.cd_sector = m.cd_sector
      and (e.gemeld_op < m.gemeld_op or (e.gemeld_op = m.gemeld_op and e.melding_id < m.melding_id))
      and m.gemeld_op - e.gemeld_op <= 3
)
