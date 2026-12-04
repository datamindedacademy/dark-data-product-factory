# City counting rules (specs)

Structured rules extracted from stakeholder interview transcripts. Agents should treat these files as the canonical source; [`help.txt`](../help.txt) and [`help2.txt`](../help2.txt) keep raw transcripts (V2 scripts from line 98 in help2.txt are caption-checked).

Wire these into the factory via `agents/*/instructions.md`, skills, or tested dbt models (see [`docs/capstone-day.md`](../docs/capstone-day.md)).

## Index

| Spec | Owner | Use when the request is about |
|------|--------|-------------------------------|
| [parking.md](parking.md) | Ilse Maes, Mobility | Parking occupancy, *vol*, hourly parking feeds |
| [citizen-reports.md](citizen-reports.md) | Bram Wouters, Data | *Meldingen*, litter, lamps, resolution time |
| [neighborhoods-residents.md](neighborhoods-residents.md) | Bram Wouters, Data | *Buurt* rankings, growth, city population |
| [resident-requests.md](resident-requests.md) | Bram Wouters, Data | Geographic scope of Leuven, how to publish one answer |
| [student-rooms.md](student-rooms.md) | Sara Janssens, Housing | *Koten*, rooms, students not in Statbel |
| [telraam.md](telraam.md) | Koen De Smet, Telraam | Window traffic counters, rush hours, bikes vs cars |
| [calendars.md](calendars.md) | Bram Wouters, Data (shared) | *Gewone werkdag*, holidays, rainy days, crew SLAs |

Ownership matches [`docs/interviews.md`](../docs/interviews.md): when two definitions conflict, the owner of the term decides.

## Glossary (Dutch → spec)

| Term | Meaning | Defined in |
|------|---------|------------|
| *vol* | Parking full at ≥ 95% occupancy | [parking.md](parking.md) |
| *buurt* | Statbel statistical sector, not district or postcode | [neighborhoods-residents.md](neighborhoods-residents.md), [citizen-reports.md](citizen-reports.md) |
| *melding* | Resident report (excludes crew channel `wijkploeg`) | [citizen-reports.md](citizen-reports.md) |
| *bewoners* / residents | Statbel population + student rooms (Sara’s rule) | [neighborhoods-residents.md](neighborhoods-residents.md), [student-rooms.md](student-rooms.md) |
| *kamer* | Registered student room in the city register | [student-rooms.md](student-rooms.md) |
| *gewone werkdag* | Mon–Fri, not a public holiday | [calendars.md](calendars.md) |

## Transcript map

| Interview story | `help.txt` region | Spec |
|-----------------|-------------------|------|
| The sign said full | Lines 1–12 | [parking.md](parking.md) |
| The sweeper who reported himself | Lines 13–21 | [citizen-reports.md](citizen-reports.md) |
| The neighbourhood that grew 300% | Lines 23–35 | [neighborhoods-residents.md](neighborhoods-residents.md) |
| Kessel-Lo called | Lines 36–59 | [resident-requests.md](resident-requests.md), [calendars.md](calendars.md) |
| The street with too few people | Lines 64–82 | [student-rooms.md](student-rooms.md) |
| Marie's spreadsheet | Lines 85–96 | [telraam.md](telraam.md) |