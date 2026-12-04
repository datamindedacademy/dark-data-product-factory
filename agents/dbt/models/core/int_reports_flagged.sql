-- One row per report as it came in, with the crew and repeat flags of the city's rules.
-- macros/rules/reports.sql: reports_flagged(...) for a requested rule.
select * from {{ reports_flagged() }} as reports
