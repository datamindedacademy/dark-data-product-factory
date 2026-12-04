-- regen = at least 1 mm, droog = exactly 0 mm, a day in between is neither.
select calendar_date, rain_mm, rain_class
from {{ ref('dim_date') }}
where (rain_mm >= 1 and rain_class is distinct from 'regen')
   or (rain_mm = 0 and rain_class is distinct from 'droog')
   or (rain_mm > 0 and rain_mm < 1 and rain_class is not null)
   or (rain_mm is null and rain_class is not null)
