-- Belgium has ten public holidays every year. A missing year in the seed would make its holidays
-- working days without any error.
select year, count(*) filter (where is_public_holiday) as public_holidays
from {{ ref('dim_date') }}
group by year
having count(*) filter (where is_public_holiday) <> 10
