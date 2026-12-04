-- One row per parking per usable hour: occupancy on that day's capacity, full from 95%.
-- macros/rules/parking.sql: parking_hours(...) for a requested rule.
select * from {{ parking_hours() }} as hours
