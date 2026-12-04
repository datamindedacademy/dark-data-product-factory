{% set product = var('product', 'fietsers') %}
select * from {{ ref('answers_' ~ product) }}