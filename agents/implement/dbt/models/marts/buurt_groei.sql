-- Growth in residents (Statbel + student rooms) per neighbourhood between two 1 January dates.
-- Only neighbourhoods with at least 500 residents in the first year; sector ZZZZ left out.
select
    a.jaar as van_jaar,
    b.jaar as tot_jaar,
    a.cd_sector,
    b.buurt,
    a.inwoners as inwoners_van,
    b.inwoners as inwoners_tot,
    (b.inwoners - a.inwoners)::double / a.inwoners * 100 as groei_procent
from {{ ref('inwoners_sector') }} a
join {{ ref('inwoners_sector') }} b on a.cd_sector = b.cd_sector and a.jaar < b.jaar
where a.is_buurt and a.inwoners >= 500
