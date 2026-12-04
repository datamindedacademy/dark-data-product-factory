-- solve_working_days: from the day after the report up to and including the solved day, crew
-- calendar. Recomputed with a plain range join, independently of the model's subquery.
with expected as (
    select r.report_id, count(d.calendar_date) as days
    from {{ ref('fct_resident_reports') }} as r
    left join {{ ref('dim_date') }} as d
        on d.calendar_date > r.reported_on
        and d.calendar_date <= r.solved_on
        and d.is_crew_working_day
    where r.is_solved
    group by r.report_id
)

select r.report_id, r.solve_working_days, e.days
from {{ ref('fct_resident_reports') }} as r
inner join expected as e using (report_id)
where r.solve_working_days <> e.days
