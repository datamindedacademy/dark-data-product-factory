-- Daily weather in Leuven, with the rain rule of the Weather Institute (Bram, video 1).
select
    datum as day,
    neerslag_mm as rain_mm,
    temperatuur_gem_c as mean_temperature_c,
    case when neerslag_mm >= 1 then 'rainy'
         when neerslag_mm = 0 then 'dry'
         else 'neither' end as rain_class
from read_csv_auto('data/weer.csv')
