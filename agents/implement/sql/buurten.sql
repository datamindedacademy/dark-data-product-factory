-- Buurten product: bevolking + student rooms (koten).
-- Data: bevolking_2022.csv, bevolking_2024.csv, koten.csv (pipe-delimited Statbel files)
-- Residents = Statbel TOTAL + eligible kamers per CD_SECTOR (specs/student-rooms.md).

-- === Full product answers in one result set (map rows to answers.json in analysis.py) ===
WITH rooms AS (
  SELECT "CD_SECTOR" AS cd_sector, count(*)::bigint AS rooms
  FROM koten
  WHERE type = 'kamer'
    AND try_cast(geregistreerd_sinds AS integer) < 2024
    AND (
      stopgezet_in IS NULL
      OR trim(cast(stopgezet_in AS varchar)) = ''
      OR try_cast(stopgezet_in AS integer) >= 2024
    )
  GROUP BY 1
),
r22 AS (
  SELECT
    b."CD_SECTOR" AS cd_sector,
    b."TOTAL"::bigint + coalesce(r.rooms, 0) AS residents
  FROM bev2022 b
  LEFT JOIN (
    SELECT "CD_SECTOR" AS cd_sector, count(*)::bigint AS rooms
    FROM koten
    WHERE type = 'kamer'
      AND try_cast(geregistreerd_sinds AS integer) < 2022
      AND (
        stopgezet_in IS NULL
        OR trim(cast(stopgezet_in AS varchar)) = ''
        OR try_cast(stopgezet_in AS integer) >= 2022
      )
    GROUP BY 1
  ) r USING (cd_sector)
),
r24 AS (
  SELECT
    b."CD_SECTOR" AS cd_sector,
    b."TX_DESCR_SECTOR_NL" AS naam,
    b."TOTAL"::bigint + coalesce(r.rooms, 0) AS residents,
    replace(b."OPPERVLAKKTE IN HM²", ',', '.')::double / 100 AS km2
  FROM bev2024 b
  LEFT JOIN rooms r USING (cd_sector)
),
growth AS (
  SELECT 100.0 * (r24.residents - r22.residents) / r22.residents AS growth
  FROM r22
  JOIN r24 USING (cd_sector)
  WHERE r22.cd_sector NOT LIKE '%ZZZZ%'
    AND r22.residents >= 500
  ORDER BY growth DESC
  LIMIT 3
),
q1 AS (
  SELECT row_number() OVER (ORDER BY growth DESC) AS rk, growth FROM growth
),
q2 AS (SELECT sum(residents)::double AS inwoners FROM r24),
q3 AS (
  SELECT residents::double AS inwoners
  FROM r24
  WHERE cd_sector = '24062A41-' OR naam ILIKE '%NAAMSESTRAAT-NOORD%'
  LIMIT 1
),
q4 AS (
  SELECT residents / km2 AS inwoners_per_km2
  FROM r24
  WHERE cd_sector NOT LIKE '%ZZZZ%' AND km2 > 0
  ORDER BY residents / km2 DESC
  LIMIT 1
)
SELECT 'q1' AS q, cast(rk AS varchar) AS k, growth::double AS v FROM q1
UNION ALL SELECT 'q2', 'inwoners', inwoners FROM q2
UNION ALL SELECT 'q3', 'inwoners', inwoners FROM q3
UNION ALL SELECT 'q4', 'inwoners_per_km2', inwoners_per_km2 FROM q4;