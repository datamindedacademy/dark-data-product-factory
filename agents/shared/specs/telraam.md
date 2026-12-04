# Telraam traffic counts

Owner: Koen De Smet, Telraam volunteer (city counting rules for Telraam data)

Applies when: hourly bike/car/pedestrian counts from window counters, rush hours, uptime, or daily averages over an hourly window.

Context: Marie’s yearly spreadsheet had UTC times, manual scaling, false evening bike drop, and zero-filled missing hours.

## Definitions

- **Telraam**: small window counter reporting bikes, cars, and pedestrians **per hour**.
- **Uptime**: fraction of the hour the counter was working; hours with uptime **below 1/2** are invalid.
- **Night column**: after dark, some traffic is classified as **night**, not as bikes or cars.

## Rules

- Counter timestamps are **UTC**; convert to local time: **+1 hour in winter**, **+2 hours in summer** (Belgium).
- **Never manually scale** counts to compensate for camera downtime — Telraam **already imputes** those hours.
- **Discard** any hour with uptime **< ½**.
- Do not interpret a winter **afternoon drop in bikes** at ~17:00 as fewer cyclists — in the dark, bikes and cars are misclassified; that volume may appear under **night**, not bikes/cars.
- For a fixed hourly window (e.g. **07:00–07:00** next day): a day **counts only if every hour in the window is valid**; if any hour is missing, **exclude the whole day** — do **not** write zero for missing hours and keep the day.

## Edge cases

- Partial days with 11 valid hours vs 12 on other days bias averages downward — exclusion is preferable to zero-fill.
- UTC correction is separate from [calendars.md](calendars.md) working-day filters — apply both when needed.

## See also

- [parking.md](parking.md) — another UTC hourly feed (parking), different stale-feed rule
- [calendars.md](calendars.md) — working days and rain for city-wide mobility questions
- [resident-requests.md](resident-requests.md) — publishing one clear answer to the city