-- Days to solve, in working days, for solved unique resident reports.
-- Working day = Monday to Friday, no public holiday, and for the crew not 11 July either.
-- The day the report came in does not count; counting starts the next working day and includes the
-- day it was solved. A report without opgelost_op is not solved yet and has no row here.
select
    m.melding_id, m.gemeld_op, m.opgelost_op, m.categorie, m.cd_sector,
    count(k.datum) as werkdagen_tot_oplossing
from {{ ref('meldingen_uniek') }} m
left join {{ ref('kalender') }} k
    on k.datum > m.gemeld_op and k.datum <= m.opgelost_op and k.is_werkdag
    and not (month(k.datum) = 7 and day(k.datum) = 11)
where m.opgelost_op is not null
group by all
