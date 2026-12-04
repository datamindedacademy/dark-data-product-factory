-- One row per day of 2024 and 2025. Working day = Monday to Friday and not a public holiday.
-- Public holidays: 1 Jan, Easter Monday, 1 May, Ascension, Whit Monday, 21 Jul, 15 Aug, 1 Nov, 11 Nov, 25 Dec.
-- The interviews list 2025 only; 2024 is derived the same way.
with feestdagen(datum) as (
    values
    (date '2024-01-01'), (date '2024-04-01'), (date '2024-05-01'), (date '2024-05-09'), (date '2024-05-20'),
    (date '2024-07-21'), (date '2024-08-15'), (date '2024-11-01'), (date '2024-11-11'), (date '2024-12-25'),
    (date '2025-01-01'), (date '2025-04-21'), (date '2025-05-01'), (date '2025-05-29'), (date '2025-06-09'),
    (date '2025-07-21'), (date '2025-08-15'), (date '2025-11-01'), (date '2025-11-11'), (date '2025-12-25')
),
dagen as (
    select unnest(generate_series(date '2024-01-01', date '2025-12-31', interval 1 day))::date as datum
)
select
    d.datum,
    isodow(d.datum) as weekdag,
    f.datum is not null as is_feestdag,
    isodow(d.datum) <= 5 and f.datum is null as is_werkdag
from dagen d
left join feestdagen f using (datum)
