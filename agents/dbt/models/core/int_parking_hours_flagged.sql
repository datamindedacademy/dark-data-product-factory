-- One row per parking per hour, with the frozen-feed flag of the city's rule.
-- macros/rules/parking.sql: parking_hours_flagged(...) for a requested rule.
select * from {{ parking_hours_flagged() }} as hours
