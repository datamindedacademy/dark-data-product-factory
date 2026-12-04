## SQL instructions for DuckDB

Write your analysis as output/analysis.py using Python with duckdb. Use `duckdb.connect()` (in-memory),
load tables with `read_csv_auto`, compute answers, and write output/answers.json with `json.dump`.

### Reading CSV files
```sql
-- Most files auto-detect:
CREATE TABLE telraam_uren AS SELECT * FROM read_csv_auto('data/telraam_uren.csv');

-- Bevolking uses pipe separator:
CREATE TABLE bevolking_2024 AS SELECT * FROM read_csv_auto('data/bevolking_2024.csv', delim='|');

-- Area column (OPPERVLAKKTE IN HM²) has decimal commas:
-- REPLACE("OPPERVLAKKTE IN HM²", ',', '.')::DOUBLE / 100.0 AS area_km2

-- auto_huishoudens_2025 uses semicolon separator:
CREATE TABLE auto_huishoudens_2025 AS SELECT * FROM read_csv_auto('data/auto_huishoudens_2025.csv', delim=';');
```

### UTC to local time (Europe/Brussels)
```sql
-- Always convert BEFORE extracting dates, hours or weekdays:
timezone('Europe/Brussels', tijdstip::TIMESTAMPTZ) AS local_time

-- Then extract what you need:
EXTRACT(HOUR FROM local_time) AS hour,          -- 0..23
EXTRACT(DOW FROM local_time) AS dow,            -- 0=Sunday, 1=Monday, ..., 6=Saturday
local_time::DATE AS local_date

-- For telraam_uren the column is called "date" (a string), cast it first:
timezone('Europe/Brussels', "date"::TIMESTAMPTZ) AS local_time
```

### Working days (excluding public holidays)
```sql
WHERE EXTRACT(DOW FROM local_time) BETWEEN 1 AND 5
  AND local_time::DATE NOT IN (
      '2025-01-01','2025-04-21','2025-05-01','2025-05-29',
      '2025-06-09','2025-07-21','2025-08-15','2025-11-01','2025-11-11','2025-12-25')

-- For 2024:
  AND local_time::DATE NOT IN (
      '2024-01-01','2024-04-01','2024-05-01','2024-05-09',
      '2024-05-20','2024-07-21','2024-08-15','2024-11-01','2024-11-11','2024-12-25')

-- For crew resolution time, also exclude 11 July and Leuven kermis:
  AND local_time::DATE NOT IN ('2025-07-11', '2025-09-01')
```

### Parking capacity on a given date
```sql
-- Use parking_capaciteit, NOT parkings.capaciteit (which is only today's value).
-- Get the latest capacity valid on or before each date:
WITH bezetting_local AS (
    SELECT *, timezone('Europe/Brussels', tijdstip::TIMESTAMPTZ) AS local_time
    FROM parking_bezetting
)
SELECT b.parking_id, b.local_time, b.vrije_plaatsen, c.capaciteit,
       1.0 - b.vrije_plaatsen::DOUBLE / c.capaciteit AS occupancy
FROM bezetting_local b
JOIN parking_capaciteit c ON b.parking_id = c.parking_id
  AND c.geldig_vanaf = (
    SELECT MAX(c2.geldig_vanaf)
    FROM parking_capaciteit c2
    WHERE c2.parking_id = b.parking_id
      AND c2.geldig_vanaf <= b.local_time::DATE
  )
```

### Stuck parking sensor (dead feed) — drop entire stretch
```sql
-- Detect runs where vrije_plaatsen is unchanged, then drop runs > 6 hours.
WITH ordered AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY parking_id ORDER BY tijdstip) AS rn
    FROM parking_bezetting
),
runs AS (
    SELECT *,
        rn - ROW_NUMBER() OVER (PARTITION BY parking_id, vrije_plaatsen ORDER BY tijdstip) AS grp
    FROM ordered
),
run_lengths AS (
    SELECT parking_id, grp, vrije_plaatsen,
        COUNT(*) AS run_len,
        MIN(tijdstip) AS run_start, MAX(tijdstip) AS run_end
    FROM runs
    GROUP BY parking_id, grp, vrije_plaatsen
)
-- Join back and exclude all hours in runs longer than 6:
SELECT r.*
FROM runs r
JOIN run_lengths rl ON r.parking_id = rl.parking_id AND r.grp = rl.grp
    AND r.vrije_plaatsen = rl.vrije_plaatsen
WHERE rl.run_len <= 6
```

### Telraam: complete days for a time window
```sql
-- Example: working days, hours 7-18 (local time) = 12 hours in the window.
-- Step 1: convert to local time, filter uptime >= 0.5
-- Step 2: count valid hours per segment per day
-- Step 3: keep only days with ALL 12 hours present
WITH valid_hours AS (
    SELECT t.segment_id,
        timezone('Europe/Brussels', t."date"::TIMESTAMPTZ) AS local_time,
        timezone('Europe/Brussels', t."date"::TIMESTAMPTZ)::DATE AS local_date,
        EXTRACT(HOUR FROM timezone('Europe/Brussels', t."date"::TIMESTAMPTZ)) AS hour,
        t.bike, t.car, t.heavy, t.pedestrian
    FROM telraam_uren t
    WHERE t.uptime >= 0.5
),
in_window AS (
    SELECT * FROM valid_hours
    WHERE hour BETWEEN 7 AND 18  -- 07:00 to 19:00 means hours 7,8,...,18
),
complete_days AS (
    SELECT segment_id, local_date
    FROM in_window
    GROUP BY segment_id, local_date
    HAVING COUNT(DISTINCT hour) = 12
)
-- Use only rows from complete days:
SELECT w.*
FROM in_window w
JOIN complete_days cd ON w.segment_id = cd.segment_id AND w.local_date = cd.local_date
```

### Residents = Statbel + student rooms
```sql
-- Active rooms on 1 January of year Y (e.g. 2024):
WITH rooms AS (
    SELECT CD_SECTOR, COUNT(*) AS n_rooms
    FROM koten
    WHERE type = 'kamer'
      AND geregistreerd_sinds < 2024
      AND (stopgezet_in IS NULL OR stopgezet_in >= 2024)
    GROUP BY CD_SECTOR
)
SELECT b.CD_SECTOR, b.TOTAL, COALESCE(r.n_rooms, 0) AS rooms,
       b.TOTAL + COALESCE(r.n_rooms, 0) AS residents
FROM bevolking_2024 b
LEFT JOIN rooms r ON b.CD_SECTOR = r.CD_SECTOR
-- ZZZZ sectors: include in city total, exclude from rankings
-- Minimum 500 residents for rankings
```

### Meldingen: exclude wijkploeg, deduplicate, resolution time
```sql
-- Step 1: only resident reports (exclude city crew)
WITH resident_reports AS (
    SELECT * FROM meldingen WHERE kanaal != 'wijkploeg'
),
-- Step 2: mark duplicates (same category + sector within 3 days of earlier report)
numbered AS (
    SELECT *,
        ROW_NUMBER() OVER (PARTITION BY categorie, CD_SECTOR ORDER BY gemeld_op) AS rn
    FROM resident_reports
),
deduplicated AS (
    SELECT n.*
    FROM numbered n
    WHERE NOT EXISTS (
        SELECT 1 FROM numbered earlier
        WHERE earlier.categorie = n.categorie
          AND earlier.CD_SECTOR = n.CD_SECTOR
          AND earlier.gemeld_op < n.gemeld_op
          AND n.gemeld_op - earlier.gemeld_op <= INTERVAL '3 days'
          AND earlier.rn < n.rn
    )
)
SELECT * FROM deduplicated
-- Resolution time: count working days between gemeld_op and opgelost_op
-- (excluding the report day, including the solution day)
-- Also exclude 11 July and Leuven kermis for crew resolution time
```

### Rain: join with weather
```sql
-- From weer table, join on the local date:
-- neerslag_mm >= 1.0  → rainy (regen)
-- neerslag_mm = 0     → dry (droog)
-- 0 < neerslag_mm < 1 → neither, exclude from both groups
WHERE w.neerslag_mm >= 1.0  -- for rainy days
WHERE w.neerslag_mm = 0     -- for dry days
```

### Common mistakes to avoid
- Never use `parkings.capaciteit` — it's only today's value. Always use `parking_capaciteit`.
- Never rescale Telraam counts — they are already scaled for uptime.
- Never fill missing hours with 0 — drop the entire day instead.
- Never include ZZZZ sectors in a ranking — but do include them in city totals.
- Always convert UTC to local time before extracting hours, dates, or weekdays.
- Check that your output JSON keys match the issue format exactly (spelling, language).
