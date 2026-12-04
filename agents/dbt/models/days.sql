-- Every day of 2024 and 2025, with the city's working days (Bram, videos 1 and 3).
with holidays(day, name) as (
    values
    (date '2024-01-01', 'Nieuwjaar'), (date '2024-04-01', 'Paasmaandag'), (date '2024-05-01', 'Dag van de Arbeid'),
    (date '2024-05-09', 'Hemelvaart'), (date '2024-05-20', 'Pinkstermaandag'), (date '2024-07-21', 'Nationale feestdag'),
    (date '2024-08-15', 'O.L.V. Hemelvaart'), (date '2024-11-01', 'Allerheiligen'), (date '2024-11-11', 'Wapenstilstand'),
    (date '2024-12-25', 'Kerstmis'),
    (date '2025-01-01', 'Nieuwjaar'), (date '2025-04-21', 'Paasmaandag'), (date '2025-05-01', 'Dag van de Arbeid'),
    (date '2025-05-29', 'Hemelvaart'), (date '2025-06-09', 'Pinkstermaandag'), (date '2025-07-21', 'Nationale feestdag'),
    (date '2025-08-15', 'O.L.V. Hemelvaart'), (date '2025-11-01', 'Allerheiligen'), (date '2025-11-11', 'Wapenstilstand'),
    (date '2025-12-25', 'Kerstmis')
), calendar as (
    select cast(d as date) as day
    from range(date '2024-01-01', date '2026-01-01', interval 1 day) t(d)
)
select
    c.day,
    year(c.day) as year,
    month(c.day) as month,
    isodow(c.day) as iso_weekday,
    h.name is not null as is_public_holiday,
    coalesce(h.name, '') as holiday_name,
    isodow(c.day) <= 5 and h.name is null as is_working_day,
    isodow(c.day) <= 5 and h.name is null
        and not (month(c.day) = 7 and day(c.day) = 11) as is_crew_working_day
from calendar c
left join holidays h on h.day = c.day
