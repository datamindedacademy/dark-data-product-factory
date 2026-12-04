-- One row per report as it came in, flagged with the city's report rules:
--   is_crew_report: channel wijkploeg, the city's own crew. Not a report from a resident.
--   is_repeat: an earlier resident report with the same category and sector came in at most 3 days
--   before it. Only the first report of a problem counts.
with reports as (
    select * from {{ ref('stg_meldingen') }}
),

resident_reports as (
    select
        report_id,
        lag(reported_on) over (
            partition by category, sector_code
            order by reported_on, report_id
        ) as previous_reported_on,
        reported_on
    from reports
    where channel <> 'wijkploeg'
)

select
    reports.*,
    reports.channel = 'wijkploeg' as is_crew_report,
    coalesce(
        resident_reports.reported_on - resident_reports.previous_reported_on <= 3,
        false
    ) as is_repeat
from reports
left join resident_reports using (report_id)
