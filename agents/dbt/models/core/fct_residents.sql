-- One row per statistical sector per year: everyone who lives there on 1 January of that year.
--   residents = Statbel's figure + one per student room (kamer). Studios are already in Statbel.
--   A room counts on 1 January of year Y when registered before Y and not stopped before Y.
--   is_neighbourhood: false for the sector Statbel could not place (code ending in ZZZZ). Keep it out
--   of rankings and lists of neighbourhoods, keep it in city totals (fct_city_residents).
with sectors as (
    select * from {{ ref('stg_bevolking') }}
),

rooms as (
    select
        sectors.year,
        sectors.sector_code,
        count(koten.room_id) as student_rooms
    from sectors
    left join {{ ref('stg_koten') }} as koten
        on koten.sector_code = sectors.sector_code
        and koten.room_type = 'kamer'
        and koten.registered_since < sectors.year
        and (koten.stopped_in is null or koten.stopped_in >= sectors.year)
    group by sectors.year, sectors.sector_code
)

select
    sectors.year,
    sectors.sector_code,
    sectors.sector_name,
    not sectors.is_unlocated as is_neighbourhood,
    sectors.statbel_residents,
    rooms.student_rooms,
    sectors.statbel_residents + rooms.student_rooms as residents,
    sectors.area_km2,
    (sectors.statbel_residents + rooms.student_rooms) / nullif(sectors.area_km2, 0) as residents_per_km2
from sectors
inner join rooms using (year, sector_code)
