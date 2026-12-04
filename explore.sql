-- Look at the city's data. Put the cursor in a statement and press Ctrl+Enter (Cmd+Enter on a Mac).
-- The tables are the CSV files in data/raw, listed in data/README.md.

-- Which tables are there?
SHOW TABLES;

-- What does one look like?
SELECT * FROM telraam_uren LIMIT 100;

-- A summary of every column: type, min, max, nulls.
SUMMARIZE weer;

-- Counters and their streets.
SELECT * FROM telraam_segmenten;

-- How many places did parking Ladeuze have on 1 April 2025?
-- The capacity changes over time, so take the latest change on or before that day.
SELECT c.capaciteit
FROM parking_capaciteit c
JOIN parkings p USING (parking_id)
WHERE p.naam = 'Ladeuze'
  AND c.geldig_vanaf <= DATE '2025-04-01'
ORDER BY c.geldig_vanaf DESC
LIMIT 1;
