-- One row per problem reported by a resident, with solve time in crew working days.
-- macros/rules/reports.sql: resident_reports(...) for a requested rule.
select * from {{ resident_reports() }} as reports
