with hourly as (
  select
    b.parking_id,
    p.naam,
    timezone('Europe/Brussels', timezone('UTC', cast(b.tijdstip as timestamp))) as local_ts,
    cast(timezone('Europe/Brussels', timezone('UTC', cast(b.tijdstip as timestamp))) as date) as local_d,
    hour(timezone('Europe/Brussels', timezone('UTC', cast(b.tijdstip as timestamp)))) as local_h,
    year(timezone('Europe/Brussels', timezone('UTC', cast(b.tijdstip as timestamp)))) as y,
    b.vrije_plaatsen
  from {{ ref('stg_parking_bezetting') }} b
  join {{ ref('stg_parkings') }} p on p.parking_id = b.parking_id
),
with_cap as (
  select
    h.*,
    c.capaciteit,
    1.0 - h.vrije_plaatsen::double / c.capaciteit as occ
  from hourly h
  asof join (
    select parking_id, cast(geldig_vanaf as date) as vanaf, capaciteit
    from {{ ref('stg_parking_capaciteit') }}
  ) c on h.parking_id = c.parking_id and h.local_d >= c.vanaf
),
flagged as (
  select
    *,
    vrije_plaatsen = lag(vrije_plaatsen) over (
      partition by parking_id order by local_ts
    ) as same_as_prev
  from with_cap
),
streak as (
  select
    *,
    sum(case when same_as_prev then 0 else 1 end) over (
      partition by parking_id order by local_ts
    ) as streak_id
  from flagged
),
streak_len as (
  select
    *,
    count(*) over (partition by parking_id, streak_id) as streak_n
  from streak
)
select * from streak_len where streak_n <= 6