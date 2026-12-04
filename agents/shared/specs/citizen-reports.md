# Citizen reports (meldingen)

Owner: Bram Wouters, City data team

Applies when: litter or other resident reports, duplicate reports, channels, or how fast issues are solved.

Context: crew channel *wijkploeg* inflated “resident” litter reports; five lamp reports were one problem; solve-time dashboard disagreed with crews on July holidays.

## Definitions

- **Resident report**: a report from a resident — **not** crew self-logging.
- **wijkploeg**: the city neighborhood crew’s own channel (`meldingen` channel value); crew rounds logged there are **city work**, not resident reports.
- **Neighborhood** (*buurt*): a **Statbel statistical sector**, not a district or postcode.
- **Same problem**: same category, same neighborhood (sector), and at most **3 days** after an earlier **resident** report for that problem.

## Rules

- **Exclude wijkploeg** from metrics framed as resident reporting or “who reports”.
- **Deduplicate**: for the same problem, **only the first resident report counts** (later ones within the 3-day window are the same problem).
- Measure **time to solve** using [calendars.md](calendars.md) (**crew working days**, report day excluded, solve day included).

## Edge cases

- Five neighbors reporting one broken lamp the next evening → **one** problem for counts and deduplication.
- Fastest-solve dashboards that use calendar days or ignore 11 July will disagree with crew reality.

## See also

- [calendars.md](calendars.md) — crew working days and resolution-time counting
- [neighborhoods-residents.md](neighborhoods-residents.md) — *buurt* as Statbel sector (same concept)