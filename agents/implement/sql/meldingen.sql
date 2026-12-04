-- Meldingen product: citizen reports.
-- Data: meldingen.csv
-- Resident rows: status opgelost, opgelost_op set, kanaal != wijkploeg (specs/citizen-reports.md).

-- === Q1: 2025 zwerfvuil resident meldingen (not deduplicated) ===
SELECT count(*)::bigint AS meldingen
FROM meldingen
WHERE status = 'opgelost'
  AND opgelost_op IS NOT NULL
  AND kanaal != 'wijkploeg'
  AND categorie = 'zwerfvuil'
  AND year(cast(gemeld_op AS date)) = 2025;

-- === Q2: deduplicated verlichting problems 2024 (3-day same sector+category window) ===
-- Implement in Python: sort by (gemeld_op, id), keep first in each sector+category if prior within 3 days.
-- See crew_working_day_hint() only for Q3.

-- === Q3: mean crew working days to solve 2024 verlichting ===
-- Use factory.calendars.resolution_working_days(gemeld, opgelost) in analysis.py:
-- Mon–Fri minus holidays in report year, exclude 11 July, exclude report day, include solve day.