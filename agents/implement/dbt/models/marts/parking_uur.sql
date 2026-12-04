-- Reliable parking hours in local time with the occupancy of that hour.
-- Occupancy = 1 - free / capacity, with the capacity valid on that local day (not parkings.capaciteit).
-- Full = occupancy of 95% or more.
-- Stuck sensor: a value unchanged for more than 6 hours in a row means the feed is dead; every hour of
-- that stretch is dropped, not just the end.
-- Averages over a window = avg(bezetting) over all remaining rows. A missing or dropped hour is just
-- absent: the other hours of that day still count (the "complete day" rule is for Telraam only).
with basis as (
    select *, tijdstip_lokaal::date as datum from {{ ref('stg_parking') }}
),
met_capaciteit as (
    select b.*, c.capaciteit
    from basis b
    asof join {{ ref('stg_parking_capaciteit') }} c
        on b.parking_id = c.parking_id and b.datum >= c.geldig_vanaf
),
reeks as (
    select *,
        sum(case when vorige is null or vorige <> vrije_plaatsen or tijdstip_utc - vorige_tijd <> interval 1 hour
                 then 1 else 0 end) over (partition by parking_id order by tijdstip_utc) as reeks_nr
    from (
        select *,
            lag(vrije_plaatsen) over (partition by parking_id order by tijdstip_utc) as vorige,
            lag(tijdstip_utc) over (partition by parking_id order by tijdstip_utc) as vorige_tijd
        from met_capaciteit
    )
),
met_lengte as (
    select *, count(*) over (partition by parking_id, reeks_nr) as uren_zelfde_waarde from reeks
)
select
    parking_id,
    parking,
    tijdstip_lokaal,
    datum,
    hour(tijdstip_lokaal) as uur,
    dayofweek(tijdstip_lokaal) as weekdag_nr,  -- 0 = Sunday ... 6 = Saturday
    vrije_plaatsen,
    capaciteit,
    1 - vrije_plaatsen::double / capaciteit as bezetting,
    (1 - vrije_plaatsen::double / capaciteit) >= 0.95 as is_vol
from met_lengte
where uren_zelfde_waarde <= 6
