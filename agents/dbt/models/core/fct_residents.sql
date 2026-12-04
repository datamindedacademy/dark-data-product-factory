-- One row per sector per year: residents by the city's rule (Statbel + student rooms on 1 January).
-- macros/rules/residents.sql: residents(...) for a requested rule.
select * from {{ residents() }} as residents
