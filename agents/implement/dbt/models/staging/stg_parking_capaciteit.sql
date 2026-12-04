-- Capacity per parking from `geldig_vanaf` until the next row of that parking (works can change it).
-- parkings.capaciteit is the current capacity only: do not use it for past days.
select parking_id, geldig_vanaf::date as geldig_vanaf, capaciteit
from read_csv('data/parking_capaciteit.csv')
