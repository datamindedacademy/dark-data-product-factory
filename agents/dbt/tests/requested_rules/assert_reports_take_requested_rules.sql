-- resident_reports(repeat_window_days=7): a report is kept when no earlier resident report of the
-- same category and sector came in at most 7 days before it. Recomputed without lag().
with residents_only as (
    select * from {{ ref('stg_meldingen') }} where channel <> 'wijkploeg'
),

expected_7 as (
    select report_id from residents_only as x
    where not exists (
        select 1 from residents_only as y
        where y.category = x.category and y.sector_code = x.sector_code
          and (y.reported_on < x.reported_on or (y.reported_on = x.reported_on and y.report_id < x.report_id))
          and x.reported_on - y.reported_on <= 7
    )
),

every_report as (
    select * from {{ ref('stg_meldingen') }}
),

-- resident_reports(exclude_crew_reports=false): crew reports count, and can make a report a repeat.
expected_with_crew as (
    select report_id from every_report as x
    where not exists (
        select 1 from every_report as y
        where y.category = x.category and y.sector_code = x.sector_code
          and (y.reported_on < x.reported_on or (y.reported_on = x.reported_on and y.report_id < x.report_id))
          and x.reported_on - y.reported_on <= 3
    )
),

requested_7 as (select report_id from {{ resident_reports(repeat_window_days=7) }} as r),
requested_with_crew as (select report_id from {{ resident_reports(exclude_crew_reports=false) }} as r)

select coalesce(e.report_id, r.report_id) as report_id, 'repeat window 7' as problem
from expected_7 as e full outer join requested_7 as r using (report_id)
where e.report_id is null or r.report_id is null

union all

select coalesce(e.report_id, r.report_id), 'crew reports counted'
from expected_with_crew as e full outer join requested_with_crew as r using (report_id)
where e.report_id is null or r.report_id is null
