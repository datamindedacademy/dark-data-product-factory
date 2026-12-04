-- One row per day of the calendar with the city's day rules. The rule lives in macros/rules/day_rules.sql;
-- a question with a requested rule calls day_rules(...) with its own values instead.
select * from {{ day_rules() }} as days
