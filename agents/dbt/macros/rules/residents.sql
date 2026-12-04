{% macro residents(count_student_rooms=none, student_room_types=none) %}
{#- One row per statistical sector per year: everyone who lives there on 1 January. The city's rule:
    Statbel + one per student room of type kamer that counts on 1 January of the year (registered
    before it, not stopped before it). residents(count_student_rooms=false) is Statbel alone.
    Without arguments this is the model fct_residents. -#}
{%- set count_rooms = rule('count_student_rooms', count_student_rooms) -%}
{%- set room_types = rule('student_room_types', student_room_types) -%}
(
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
            and koten.room_type in ({{ sql_list(room_types) }})
            and koten.registered_since < sectors.year
            and (koten.stopped_in is null or koten.stopped_in >= sectors.year)
        group by sectors.year, sectors.sector_code
    ),

    counted as (
        select
            sectors.year,
            sectors.sector_code,
            sectors.sector_name,
            not sectors.is_unlocated as is_neighbourhood,
            sectors.statbel_residents,
            {% if count_rooms %}rooms.student_rooms{% else %}0{% endif %} as student_rooms,
            sectors.area_km2
        from sectors
        inner join rooms using (year, sector_code)
    )

    select
        year,
        sector_code,
        sector_name,
        is_neighbourhood,
        statbel_residents,
        student_rooms,
        statbel_residents + student_rooms as residents,
        area_km2,
        (statbel_residents + student_rooms) / nullif(area_km2, 0) as residents_per_km2
    from counted
)
{% endmacro %}

{% macro neighbourhood_growth(growth_min_residents=none, count_student_rooms=none, student_room_types=none) %}
{#- One row per neighbourhood per pair of years: growth in residents in %. A ranking only counts
    neighbourhoods with at least growth_min_residents residents in the first year (the city's rule:
    500); growth_rank 1 is the fastest of those. Without arguments this is fct_neighbourhood_growth. -#}
{%- set min_residents = rule('growth_min_residents', growth_min_residents) -%}
{%- set source = ref('fct_residents')
        if is_city_rule({'count_student_rooms': count_student_rooms, 'student_room_types': student_room_types})
        else residents(count_student_rooms, student_room_types) -%}
(
    with neighbourhoods as (
        select * from {{ source }} as r where is_neighbourhood
    ),

    pairs as (
        select
            first_year.sector_code,
            first_year.sector_name,
            first_year.year as from_year,
            last_year.year as to_year,
            first_year.residents as residents_from,
            last_year.residents as residents_to,
            100.0 * (last_year.residents - first_year.residents) / first_year.residents as growth_pct,
            first_year.residents >= {{ min_residents }} as is_eligible_for_ranking
        from neighbourhoods as first_year
        inner join neighbourhoods as last_year
            on last_year.sector_code = first_year.sector_code
            and last_year.year > first_year.year
    ),

    ranked as (
        select
            sector_code,
            from_year,
            to_year,
            rank() over (partition by from_year, to_year order by growth_pct desc) as growth_rank
        from pairs
        where is_eligible_for_ranking
    )

    select pairs.*, ranked.growth_rank
    from pairs
    left join ranked using (sector_code, from_year, to_year)
)
{% endmacro %}
