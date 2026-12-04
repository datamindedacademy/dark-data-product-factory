-- One row per neighbourhood per pair of years, ranked by the city's 500-resident rule.
-- macros/rules/residents.sql: neighbourhood_growth(...) for a requested rule.
select * from {{ neighbourhood_growth() }} as growth
