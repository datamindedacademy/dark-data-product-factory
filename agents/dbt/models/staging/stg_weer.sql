-- One row per day: rain and mean temperature in Leuven. Dates are already local.
select
    datum as weather_date,
    neerslag_mm as rain_mm,
    temperatuur_gem_c as temperature_mean_c
from {{ source('raw', 'weer') }}
