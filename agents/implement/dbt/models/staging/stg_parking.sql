-- One row per parking per hour. `tijdstip` is UTC and unlabelled: convert to Europe/Brussels.
-- The feed gives free places, not cars.
select
    b.parking_id,
    p.naam as parking,
    b.tijdstip as tijdstip_utc,
    (b.tijdstip at time zone 'UTC') at time zone 'Europe/Brussels' as tijdstip_lokaal,
    b.vrije_plaatsen
from read_csv('data/parking_bezetting.csv') as b
join read_csv('data/parkings.csv') as p using (parking_id)
