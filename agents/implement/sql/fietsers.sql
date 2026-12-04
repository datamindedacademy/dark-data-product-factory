-- Fietsers product: Brusselsestraat Q1/Q3 + per-street Q2.
-- Data (workspace): data/telraam_uren.csv, telraam_segmenten.csv, weer.csv
-- In output/analysis.py prefer fragment tools: telraam_local_time('u.date'), gewone_werkdag_sql('d').
-- Below uses the same expressions inline so run_sql can paste verbatim.

-- local_ts(col) =
--   timezone('Europe/Brussels', timezone('UTC', CAST(col AS TIMESTAMP)))
-- gewone_werkdag(d) = weekday Mon–Fri and not in 2025 Belgian public holidays (specs/calendars.md)

-- === Q1: mean daily bikes and cars, Brusselsestraat, gewone werkdag 2025, hours 7–18 ===
WITH hr AS (
  SELECT
    cast(timezone('Europe/Brussels', timezone('UTC', CAST(u.date AS TIMESTAMP))) AS date) AS d,
    uptime,
    bike,
    car
  FROM uren u
  JOIN seg s ON s.segment_id = u.segment_id
  WHERE s.straat = 'Brusselsestraat'
    AND year(timezone('Europe/Brussels', timezone('UTC', CAST(u.date AS TIMESTAMP)))) = 2025
    AND hour(timezone('Europe/Brussels', timezone('UTC', CAST(u.date AS TIMESTAMP)))) BETWEEN 7 AND 18
),
daily AS (
  SELECT
    d,
    count(*) AS n,
    min(uptime) AS mu,
    sum(CASE WHEN uptime >= 0.5 THEN bike ELSE 0 END) AS bikes,
    sum(CASE WHEN uptime >= 0.5 THEN car ELSE 0 END) AS cars
  FROM hr
  GROUP BY d
)
SELECT avg(bikes) AS fietsers, avg(cars) AS autos
FROM daily
WHERE n = 12
  AND mu >= 0.5
  AND dayofweek(d) BETWEEN 1 AND 5
  AND cast(d AS date) NOT IN (
    DATE '2025-01-01', DATE '2025-04-21', DATE '2025-05-01', DATE '2025-05-29',
    DATE '2025-06-09', DATE '2025-07-21', DATE '2025-08-15', DATE '2025-11-01',
    DATE '2025-11-11', DATE '2025-12-25'
  );

-- === Q2: bike share per straat, all 2025 hours, uptime >= 0.5 ===
SELECT
  s.straat,
  sum(CASE WHEN u.uptime >= 0.5 THEN u.bike ELSE 0 END)
    / nullif(
        sum(CASE WHEN u.uptime >= 0.5 THEN u.bike + u.car + u.heavy ELSE 0 END),
        0
      ) AS bike_share
FROM uren u
JOIN seg s ON s.segment_id = u.segment_id
WHERE year(timezone('Europe/Brussels', timezone('UTC', CAST(u.date AS TIMESTAMP)))) = 2025
GROUP BY 1;

-- === Q3: mean daily bikes dry vs rain (join weer), same daily filter as Q1 ===
WITH hr AS (
  SELECT
    cast(timezone('Europe/Brussels', timezone('UTC', CAST(u.date AS TIMESTAMP))) AS date) AS d,
    uptime,
    bike
  FROM uren u
  JOIN seg s ON s.segment_id = u.segment_id
  WHERE s.straat = 'Brusselsestraat'
    AND year(timezone('Europe/Brussels', timezone('UTC', CAST(u.date AS TIMESTAMP)))) = 2025
    AND hour(timezone('Europe/Brussels', timezone('UTC', CAST(u.date AS TIMESTAMP)))) BETWEEN 7 AND 18
),
daily AS (
  SELECT
    d,
    count(*) AS n,
    min(uptime) AS mu,
    sum(CASE WHEN uptime >= 0.5 THEN bike ELSE 0 END) AS bikes
  FROM hr
  GROUP BY d
),
valid AS (
  SELECT d.d, d.bikes, w.neerslag_mm
  FROM daily d
  JOIN weer w ON w.datum = d.d
  WHERE d.n = 12
    AND d.mu >= 0.5
    AND dayofweek(d.d) BETWEEN 1 AND 5
    AND cast(d.d AS date) NOT IN (
      DATE '2025-01-01', DATE '2025-04-21', DATE '2025-05-01', DATE '2025-05-29',
      DATE '2025-06-09', DATE '2025-07-21', DATE '2025-08-15', DATE '2025-11-01',
      DATE '2025-11-11', DATE '2025-12-25'
    )
)
SELECT
  avg(bikes) FILTER (WHERE neerslag_mm = 0) AS droog,
  avg(bikes) FILTER (WHERE neerslag_mm >= 1) AS regen
FROM valid;