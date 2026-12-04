# Parking occupancy

Owner: Ilse Maes, Mobility

Applies when: hourly parking feeds, website occupancy, whether a lot is *vol*, or comparing to roadside signs.

Context: shop owner saw Parking Ladeuze “half empty at 3” on the website while the ring-road sign said full — three counting mistakes in the feed.

## Definitions

- **Occupancy**: `1 - (free_places / capacity)` — the feed reports **free places**, not cars inside.
- **Capacity**: the lot’s capacity **on that day**. Use `parking_capaciteit` (capacity over time), not current capacity from `parkings` alone — e.g. Ladeuze lost two floors during works.
- **Full** (*vol*): occupancy **≥ 95%**, matching the sign — not 100%.

## Rules

- Treat feed timestamps as **UTC**; shift to local time before labeling an hour (e.g. winter +1 h, summer +2 h for display aligned with shopper experience).
- Compute occupancy with **that day’s** capacity from `parking_capaciteit`; the `parkings` table only reflects today’s capacity.
- Label a lot as full only at **95% or more** occupancy.
- If the reported free-place count **does not change for more than six consecutive hours**, treat the feed as **dead**: **drop every hour** in that stretch, not only the last hour.

## Edge cases

- A stuck sensor can show “full all night” while the lot is not full — apply the six-hour unchanged rule before trusting the series.

## See also

- [calendars.md](calendars.md) — not used for occupancy; local time adjustment is separate from working days