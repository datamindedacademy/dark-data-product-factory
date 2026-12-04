-- Parkeren product: Ladeuze / Bruul / Station Kessel-Lo.
-- Data: parking_bezetting.csv, parkings.csv, parking_capaciteit.csv
-- local_ts(col) = timezone('Europe/Brussels', timezone('UTC', CAST(col AS TIMESTAMP)))
-- Rules: specs/parking.md — occupancy from vrije_plaatsen + capaciteit (ASOF geldig_vanaf); full >= 0.95;
--        drop frozen feeds (same vrije_plaatsen > 6 hours in a row).

-- === Base hourly occupancy (register result as table `base` in analysis.py) ===
WITH hourly AS (
  SELECT
    b.parking_id,
    p.naam,
    timezone('Europe/Brussels', timezone('UTC', CAST(b.tijdstip AS TIMESTAMP))) AS local_ts,
    cast(timezone('Europe/Brussels', timezone('UTC', CAST(b.tijdstip AS TIMESTAMP))) AS date) AS local_d,
    hour(timezone('Europe/Brussels', timezone('UTC', CAST(b.tijdstip AS TIMESTAMP)))) AS local_h,
    year(timezone('Europe/Brussels', timezone('UTC', CAST(b.tijdstip AS TIMESTAMP)))) AS y,
    b.vrije_plaatsen
  FROM bezetting b
  JOIN parkings p ON p.parking_id = b.parking_id
),
with_cap AS (
  SELECT
    h.*,
    c.capaciteit,
    1.0 - h.vrije_plaatsen::double / c.capaciteit AS occ
  FROM hourly h
  ASOF JOIN (
    SELECT parking_id, cast(geldig_vanaf AS date) AS vanaf, capaciteit
    FROM capaciteit
  ) c ON h.parking_id = c.parking_id AND h.local_d >= c.vanaf
),
flagged AS (
  SELECT
    *,
    vrije_plaatsen = lag(vrije_plaatsen) OVER (
      PARTITION BY parking_id ORDER BY local_ts
    ) AS same_as_prev
  FROM with_cap
),
streak AS (
  SELECT
    *,
    sum(CASE WHEN same_as_prev THEN 0 ELSE 1 END) OVER (
      PARTITION BY parking_id ORDER BY local_ts
    ) AS streak_id
  FROM flagged
),
streak_len AS (
  SELECT *, count(*) OVER (PARTITION BY parking_id, streak_id) AS streak_n
  FROM streak
)
SELECT * FROM streak_len WHERE streak_n <= 6;

-- === Q1: Saturday 2025, hours 13–16, avg occupancy per parking ===
-- (run on `base` from above)
SELECT naam, avg(occ) AS occ
FROM base
WHERE y = 2025 AND dayofweek(local_d) = 6 AND local_h IN (13, 14, 15, 16)
GROUP BY 1;

-- === Q2: 2025 hours at >= 95% for named parkings ===
SELECT naam, count(*)::bigint AS n
FROM base
WHERE y = 2025
  AND naam IN ('Ladeuze', 'Bruul', 'Station Kessel-Lo')
  AND occ >= 0.95
GROUP BY 1;

-- === Q3: Ladeuze mean occupancy April 2025 ===
SELECT avg(occ) AS occ
FROM base
WHERE y = 2025 AND naam = 'Ladeuze' AND month(local_d) = 4;