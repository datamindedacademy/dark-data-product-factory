-- Fietsers product: Brusselsestraat Q1/Q3 + per-street Q2.
-- Run with DuckDB and data/telraam_uren.csv, telraam_segmenten.csv, weer.csv (workspace data/).
-- Rules: specs/telraam.md, specs/calendars.md — see factory/fietsers_reference.py for full answers.

-- Local hour labelling for this product oracle (UTC timestamps + 1 hour).
-- Window: hours 7–18 inclusive; uptime >= 0.5; drop partial days; gewone werkdag + 2025 holidays.

-- Q1 snippet (mean daily bikes/cars on Brusselsestraat):
--   WITH ... daily totals per d WHERE n_hours=12 AND min_uptime>=0.5 AND weekday AND NOT holiday
--   SELECT avg(bikes), avg(cars)

-- Q2: all 2025, group by straat, bike / (bike+car+heavy) with uptime filter.

-- Q3: same daily bikes as Q1, join weer; droog neerslag_mm=0, regen >=1.