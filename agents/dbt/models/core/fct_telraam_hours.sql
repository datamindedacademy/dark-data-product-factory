-- One row per Telraam counter per hour in local time, valid flag by the city's uptime rule.
-- macros/rules/telraam.sql: telraam_hours(...) and telraam_complete_days(hour_from, hour_to, ...).
select * from {{ telraam_hours() }} as hours
