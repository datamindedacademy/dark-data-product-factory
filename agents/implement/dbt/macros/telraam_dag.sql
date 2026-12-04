{# Per street and local day: totals over the local hours start_uur <= hour < eind_uur.
   A day counts only if EVERY hour of the window is reliable: a gap is never filled with zero. #}
{% macro telraam_dag(start_uur, eind_uur) %}
select
    straat,
    datum,
    sum(bike) as fietsers,
    sum(car) as autos,
    sum(heavy) as vrachtwagens,
    sum(pedestrian) as voetgangers
from {{ ref('telraam_uur') }}
where uur >= {{ start_uur }} and uur < {{ eind_uur }}
group by straat, datum
having count(distinct uur) = {{ eind_uur - start_uur }}
{% endmacro %}
