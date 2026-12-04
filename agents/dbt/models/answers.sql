-- The answers to the request: one row per number, built on the core models.
--   question: Q1, Q2, ...   key: the key in the answer format, '' for a question with one number
--   value: the number, not rounded
-- Implement rewrites this file for every request. This template has no rows.
select
    cast(null as varchar) as question,
    cast(null as varchar) as key,
    cast(null as double) as value
where false
