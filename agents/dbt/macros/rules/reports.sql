{% macro reports_flagged(repeat_window_days=none, exclude_crew_reports=none) %}
{#- One row per report as it came in, with flags. is_crew_report: channel wijkploeg. is_repeat: an
    earlier counted report with the same category and sector came in at most repeat_window_days
    before it (the city's rule: 3). While crew reports are excluded (the city's rule), they never make
    a resident report a repeat. Without arguments this is the model int_reports_flagged. -#}
{%- set window = rule('repeat_window_days', repeat_window_days) -%}
{%- set exclude_crew = rule('exclude_crew_reports', exclude_crew_reports) -%}
(
    with reports as (
        select * from {{ ref('stg_meldingen') }}
    ),

    counted as (
        select
            report_id,
            reported_on,
            lag(reported_on) over (
                partition by category, sector_code
                order by reported_on, report_id
            ) as previous_reported_on
        from reports
        {% if exclude_crew %}where channel <> 'wijkploeg'{% endif %}
    )

    select
        reports.*,
        reports.channel = 'wijkploeg' as is_crew_report,
        coalesce(counted.reported_on - counted.previous_reported_on <= {{ window }}, false) as is_repeat
    from reports
    left join counted using (report_id)
)
{% endmacro %}

{% macro resident_reports(repeat_window_days=none, exclude_crew_reports=none, working_weekdays=none,
                          exclude_public_holidays=none, crew_days_off=none) %}
{#- One row per problem reported: repeats left out, and crew reports while exclude_crew_reports (the
    city's rule). solve_working_days: crew working days from the day after the report up to and
    including the solved day (the city's rule: Monday to Friday, no public holiday, not 11 July).
    Without arguments this is the model fct_resident_reports. -#}
{%- set exclude_crew = rule('exclude_crew_reports', exclude_crew_reports) -%}
{%- set reports = ref('int_reports_flagged')
        if is_city_rule({'repeat_window_days': repeat_window_days, 'exclude_crew_reports': exclude_crew_reports})
        else reports_flagged(repeat_window_days, exclude_crew_reports) -%}
{%- set days = ref('dim_date')
        if is_city_rule({'working_weekdays': working_weekdays, 'exclude_public_holidays': exclude_public_holidays,
                         'crew_days_off': crew_days_off})
        else day_rules(working_weekdays=working_weekdays, exclude_public_holidays=exclude_public_holidays,
                       crew_days_off=crew_days_off) -%}
(
    with kept as (
        select * from {{ reports }} as r
        where not is_repeat {% if exclude_crew %}and not is_crew_report{% endif %}
    ),

    crew_days as (
        select calendar_date from {{ days }} as d where is_crew_working_day
    )

    select
        kept.report_id,
        kept.reported_on,
        kept.category,
        kept.sector_code,
        kept.status,
        kept.channel,
        kept.solved_on,
        kept.solved_on is not null as is_solved,
        case when kept.solved_on is not null then (
            select count(*) from crew_days
            where crew_days.calendar_date > kept.reported_on
              and crew_days.calendar_date <= kept.solved_on
        ) end as solve_working_days
    from kept
)
{% endmacro %}
