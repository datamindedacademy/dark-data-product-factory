-- One row per problem reported by a resident: crew reports (wijkploeg) and repeats are left out.
-- solve_working_days: the working days from the day after the report up to and including the day it
-- was solved, where 11 July (the crews' day off) is not a working day either. Null when not solved.
with reports as (
    select * from {{ ref('int_reports_flagged') }}
    where not is_crew_report and not is_repeat
),

crew_days as (
    select calendar_date from {{ ref('dim_date') }} where is_crew_working_day
)

select
    reports.report_id,
    reports.reported_on,
    reports.category,
    reports.sector_code,
    reports.status,
    reports.channel,
    reports.solved_on,
    reports.solved_on is not null as is_solved,
    case when reports.solved_on is not null then (
        select count(*) from crew_days
        where crew_days.calendar_date > reports.reported_on
          and crew_days.calendar_date <= reports.solved_on
    ) end as solve_working_days
from reports
