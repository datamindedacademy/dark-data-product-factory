-- Residents on 1 January per statistical sector (= neighbourhood): Statbel + one resident per student room.
-- Statbel misses students in rooms (they keep their domicile elsewhere). Studios are never added.
-- A room counts on 1 January of year Y when registered before Y and not stopped before Y.
-- Sector ZZZZ ("niet te lokaliseren") is not a neighbourhood: it counts for the city, not in rankings.
with kamers as (
    select b.jaar, k.cd_sector, count(*) as kamers
    from {{ ref('stg_koten') }} k
    cross join (select distinct jaar from {{ ref('stg_bevolking') }}) b
    where k.type = 'kamer'
      and k.geregistreerd_sinds < b.jaar
      and (k.stopgezet_in is null or k.stopgezet_in >= b.jaar)
    group by b.jaar, k.cd_sector
)
select
    b.jaar,
    b.cd_sector,
    b.buurt,
    b.statbel,
    coalesce(k.kamers, 0) as kamers,
    b.statbel + coalesce(k.kamers, 0) as inwoners,
    b.oppervlakte_hm2 / 100.0 as oppervlakte_km2,
    b.cd_sector not like '%ZZZZ' as is_buurt
from {{ ref('stg_bevolking') }} b
left join kamers k on k.jaar = b.jaar and k.cd_sector = b.cd_sector
