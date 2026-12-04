-- residents(count_student_rooms=false) is Statbel alone.
select year, sector_code, 'Statbel only' as problem
from {{ residents(count_student_rooms=false) }} as r
where residents <> statbel_residents or student_rooms <> 0

union all

-- residents(student_room_types=['kamer', 'studio']) adds studios too, by the same 1 January rule.
select requested.year, requested.sector_code, 'rooms and studios'
from {{ residents(student_room_types=['kamer', 'studio']) }} as requested
inner join (
    select sectors.year, sectors.sector_code, count(koten.room_id) as rooms
    from {{ ref('stg_bevolking') }} as sectors
    left join {{ ref('stg_koten') }} as koten
        on koten.sector_code = sectors.sector_code
        and koten.registered_since < sectors.year
        and (koten.stopped_in is null or koten.stopped_in >= sectors.year)
    group by sectors.year, sectors.sector_code
) as expected using (year, sector_code)
where requested.student_rooms <> expected.rooms
   or requested.residents <> requested.statbel_residents + expected.rooms
