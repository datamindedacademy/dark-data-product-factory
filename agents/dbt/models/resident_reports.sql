-- Reports by residents that count (Bram, video 3): no wijkploeg (the city's own crew), and a report
-- with the same category and sector at most 3 days after an earlier resident report is the same
-- problem, so only the first one stays. Time to solve in crew working days.
with residents as (
    select * from read_csv_auto('data/meldingen.csv') where kanaal <> 'wijkploeg'
), first_reports as (
    select r.*
    from residents r
    where not exists (
        select 1 from residents e
        where e.categorie = r.categorie
          and e.CD_SECTOR = r.CD_SECTOR
          and (e.gemeld_op < r.gemeld_op or (e.gemeld_op = r.gemeld_op and e.melding_id < r.melding_id))
          and date_diff('day', e.gemeld_op, r.gemeld_op) <= 3
    )
)
select
    f.melding_id as report_id,
    f.gemeld_op as reported_on,
    f.categorie as category,
    f.CD_SECTOR as sector_code,
    f.status,
    f.opgelost_op as solved_on,
    f.kanaal as channel,
    case when f.opgelost_op is null then null
         else (select count(*) from {{ ref('days') }} d
               where d.is_crew_working_day and d.day > f.gemeld_op and d.day <= f.opgelost_op)
    end as working_days_to_solve
from first_reports f
