-- Parking feed hours that count (Ilse, video 4): Leuven time, capacity of that day, frozen runs left out.
with feed as (
    select *, cast(tijdstip as timestamp) as ts
    from read_csv_auto('data/parking_bezetting.csv')
), changes as (
    select *, (vrije_plaatsen is distinct from lag(vrije_plaatsen) over (partition by parking_id order by ts))::int as changed
    from feed
), runs as (
    select *, sum(changed) over (partition by parking_id order by ts) as run_id from changes
), sized as (
    select *, count(*) over (partition by parking_id, run_id) as run_length from runs
), local as (
    select parking_id, ts as hour_utc, vrije_plaatsen,
           timezone('Europe/Brussels', timezone('UTC', ts)) as hour_local
    from sized
    where run_length <= 6          -- more than 6 identical readings in a row: a frozen feed, drop the whole run
), capacity as (
    select parking_id, cast(geldig_vanaf as date) as valid_from,
           lead(cast(geldig_vanaf as date), 1, date '9999-12-31') over (partition by parking_id order by geldig_vanaf) as valid_to,
           capaciteit
    from read_csv_auto('data/parking_capaciteit.csv')
)
select
    l.parking_id,
    p.naam as parking_name,
    l.hour_utc,
    l.hour_local,
    cast(l.hour_local as date) as day_local,
    hour(l.hour_local) as hour_of_day,
    l.vrije_plaatsen as free_places,
    c.capaciteit as capacity,
    1 - l.vrije_plaatsen / c.capaciteit::double as occupancy,
    1 - l.vrije_plaatsen / c.capaciteit::double >= 0.95 as is_full
from local l
join read_csv_auto('data/parkings.csv') p using (parking_id)
join capacity c
  on c.parking_id = l.parking_id
 and cast(l.hour_local as date) >= c.valid_from
 and cast(l.hour_local as date) < c.valid_to
